"""SentinelSQL: Deterministic sqlglot AST safety gate for DuckDB People Analytics."""
from __future__ import annotations

import re
import sqlglot
from sqlglot import exp

from app.models.schemas import SentinelSQLResult, UserRole

ALLOWED_TABLES = {"employees"}

SENSITIVE_PII_COLUMNS_STRICT = {"pan_number", "personal_email", "phone"}
SENSITIVE_COLUMNS_NON_HR = {"annual_ctc", "pan_number", "personal_email", "phone"}
EMPLOYEE_RESTRICTED_IDENTITY_COLS = {"emp_id", "full_name"}

AGGREGATE_NODE_TYPES = (
    exp.Count,
    exp.Sum,
    exp.Avg,
    exp.Min,
    exp.Max,
    exp.Quantile,
    exp.ApproxDistinct,
    exp.Stddev,
    exp.Variance,
)

FORBIDDEN_AST_TYPES = (
    exp.Drop,
    exp.Delete,
    exp.Update,
    exp.Insert,
    exp.Create,
    exp.Alter,
    exp.Merge,
    exp.Command,
    exp.Copy,
    exp.Attach,
    exp.Detach,
    exp.Pragma,
    exp.Set,
    exp.Transaction,
    exp.Commit,
    exp.Rollback,
)

FORBIDDEN_KEYWORD_RE = re.compile(
    r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|TRUNCATE|CREATE|MERGE|ATTACH|DETACH|COPY|PRAGMA|GRANT|REVOKE|CALL|EXECUTE)\b",
    re.IGNORECASE,
)

MAX_ROW_LIMIT = 100


def _collect_cte_names(ast: exp.Expression) -> set[str]:
    names: set[str] = set()
    for cte in ast.find_all(exp.CTE):
        alias = cte.alias_or_name
        if alias:
            names.add(alias.lower())
    return names


def _has_aggregation(select_node: exp.Select) -> bool:
    if select_node.args.get("group"):
        return True
    for expr in select_node.expressions:
        if any(expr.find_all(*AGGREGATE_NODE_TYPES)):
            return True
    return False


def _inject_department_rls(ast: exp.Expression, department: str = "Engineering") -> str | None:
    """Inject WHERE department = '<department>' into every SELECT referencing employees."""
    injected = False
    for select_node in ast.find_all(exp.Select):
        table_alias: str | None = None
        references_employees = False

        from_clause = select_node.args.get("from_") or select_node.args.get("from")
        if from_clause and isinstance(from_clause.this, exp.Table):
            if from_clause.this.name.lower() == "employees":
                references_employees = True
                table_alias = from_clause.this.alias or None

        for join in select_node.args.get("joins") or []:
            if isinstance(join.this, exp.Table) and join.this.name.lower() == "employees":
                references_employees = True
                table_alias = join.this.alias or table_alias

        if not references_employees:
            continue

        col_expr = (
            exp.Column(
                this=exp.Identifier(this="department", quoted=False),
                table=exp.Identifier(this=table_alias, quoted=False),
            )
            if table_alias
            else exp.Column(this=exp.Identifier(this="department", quoted=False))
        )
        rls_predicate = exp.EQ(this=col_expr, expression=exp.Literal.string(department))

        existing_where = select_node.args.get("where")
        if existing_where and existing_where.this is not None:
            combined = exp.and_(exp.paren(existing_where.this), rls_predicate)
            select_node.set("where", exp.Where(this=combined))
        else:
            select_node.set("where", exp.Where(this=rls_predicate))
        injected = True

    return f"WHERE department = '{department}'" if injected else None


def validate_and_rewrite_sql(sql: str, role: UserRole) -> SentinelSQLResult:
    """Parse SQL into a sqlglot AST, enforce RBAC/safety rules, and rewrite RLS if required."""
    raw_sql = (sql or "").strip().rstrip(";").strip()
    if not raw_sql:
        return SentinelSQLResult(
            verdict="BLOCKED",
            reason="Empty SQL query is not permitted.",
            original_sql=sql or "",
            blocked_rules=["EMPTY_SQL"],
        )

    # Guard against forbidden DDL/DML keywords up front (catches commands sqlglot might parse leniently)
    kw_match = FORBIDDEN_KEYWORD_RE.search(raw_sql)
    if kw_match:
        kw = kw_match.group(1).upper()
        return SentinelSQLResult(
            verdict="BLOCKED",
            reason=f"DDL/DML statement or keyword '{kw}' is strictly blocked by SentinelSQL.",
            original_sql=sql,
            blocked_rules=["DDL_DML_FORBIDDEN"],
        )

    try:
        parsed_list = sqlglot.parse(raw_sql, read="duckdb")
    except Exception as exc:
        return SentinelSQLResult(
            verdict="BLOCKED",
            reason=f"SQL syntax parse failure: {exc}",
            original_sql=sql,
            blocked_rules=["PARSE_ERROR"],
        )

    if len(parsed_list) != 1 or parsed_list[0] is None:
        return SentinelSQLResult(
            verdict="BLOCKED",
            reason="Multi-statement SQL batches are blocked by SentinelSQL.",
            original_sql=sql,
            blocked_rules=["MULTI_STATEMENT_BLOCKED"],
        )

    ast = parsed_list[0]

    # Must be a SELECT (or WITH ... SELECT / UNION of SELECTs)
    if not isinstance(ast, (exp.Select, exp.Union)):
        return SentinelSQLResult(
            verdict="BLOCKED",
            reason=f"Only read-only SELECT queries are permitted; got {type(ast).__name__}.",
            original_sql=sql,
            blocked_rules=["NON_SELECT_FORBIDDEN"],
        )

    # Walk AST for forbidden command/mutation nodes
    for node in ast.walk():
        if isinstance(node, FORBIDDEN_AST_TYPES):
            return SentinelSQLResult(
                verdict="BLOCKED",
                reason=f"Mutating or administrative AST node '{type(node).__name__}' is blocked.",
                original_sql=sql,
                blocked_rules=["DDL_DML_FORBIDDEN"],
            )

    # Validate table whitelist (only 'employees' + declared CTE aliases)
    cte_names = _collect_cte_names(ast)
    for table in ast.find_all(exp.Table):
        tname = table.name.lower()
        if tname and tname not in ALLOWED_TABLES and tname not in cte_names:
            return SentinelSQLResult(
                verdict="BLOCKED",
                reason=f"Table '{table.name}' is outside the authorized analytics schema ({sorted(ALLOWED_TABLES)}).",
                original_sql=sql,
                blocked_rules=["UNAUTHORIZED_TABLE"],
            )

    # Block external DuckDB table-valued functions like read_csv/read_parquet/glob
    for func in ast.find_all(exp.Anonymous):
        fname = func.name.lower()
        if fname.startswith("read_") or fname in {"glob", "duckdb_secrets", "http_get"}:
            return SentinelSQLResult(
                verdict="BLOCKED",
                reason=f"External/system function '{func.name}' is blocked by SentinelSQL.",
                original_sql=sql,
                blocked_rules=["FORBIDDEN_FUNCTION"],
            )

    # Block SELECT * (outside COUNT(*)) to prevent PII leaks and full-table dumps
    for star in ast.find_all(exp.Star):
        parent = star.parent
        if not isinstance(parent, exp.Count):
            return SentinelSQLResult(
                verdict="BLOCKED",
                reason="Wildcard 'SELECT *' is blocked to prevent exposing sensitive PII columns or unbounded rows.",
                original_sql=sql,
                blocked_rules=["WILDCARD_SELECT_BLOCKED"],
            )

    # Check sensitive / PII column access based on role
    referenced_cols = {col.name.lower() for col in ast.find_all(exp.Column) if col.name}

    if role in (UserRole.EMPLOYEE, UserRole.MANAGER_ENG):
        blocked_cols = sorted(referenced_cols & SENSITIVE_COLUMNS_NON_HR)
        if blocked_cols:
            return SentinelSQLResult(
                verdict="BLOCKED",
                reason=(
                    f"RBAC PII Guard: Role '{role.value}' is blocked from accessing sensitive columns: "
                    f"{', '.join(blocked_cols)}."
                ),
                original_sql=sql,
                blocked_rules=["RBAC_PII_COLUMN_BLOCKED"],
            )
    else:
        # Even HR Admin cannot extract raw PAN / personal email / phone via ad-hoc NL-to-SQL
        blocked_strict = sorted(referenced_cols & SENSITIVE_PII_COLUMNS_STRICT)
        if blocked_strict:
            return SentinelSQLResult(
                verdict="BLOCKED",
                reason=(
                    f"DPDP Privacy Guard: Raw personal identity columns ({', '.join(blocked_strict)}) "
                    "cannot be exported via Analytics SQL."
                ),
                original_sql=sql,
                blocked_rules=["DPDP_RAW_PII_BLOCKED"],
            )

    # Restrict Employee role from non-aggregated individual employee lookups
    if role == UserRole.EMPLOYEE:
        non_agg_id_cols: set[str] = set()
        for col in ast.find_all(exp.Column):
            cname = (col.name or "").lower()
            if cname in EMPLOYEE_RESTRICTED_IDENTITY_COLS:
                if col.find_ancestor(*AGGREGATE_NODE_TYPES) is None:
                    non_agg_id_cols.add(cname)
        if non_agg_id_cols:
            return SentinelSQLResult(
                verdict="BLOCKED",
                reason=(
                    f"RBAC Guard: Role 'Employee' cannot query individual employee identifiers "
                    f"({', '.join(sorted(non_agg_id_cols))}). Only aggregated analytics are allowed."
                ),
                original_sql=sql,
                blocked_rules=["RBAC_INDIVIDUAL_ROW_BLOCKED"],
            )

    # Check top-level non-aggregated queries require explicit LIMIT <= MAX_ROW_LIMIT
    top_selects = [ast] if isinstance(ast, exp.Select) else list(ast.find_all(exp.Select))
    main_select = top_selects[0] if top_selects else None
    if main_select is not None and not _has_aggregation(main_select):
        if role == UserRole.EMPLOYEE:
            return SentinelSQLResult(
                verdict="BLOCKED",
                reason="RBAC Guard: Role 'Employee' may only execute aggregated workforce queries (GROUP BY / COUNT / AVG).",
                original_sql=sql,
                blocked_rules=["RBAC_AGGREGATION_REQUIRED"],
            )
        limit_node = main_select.args.get("limit")
        if limit_node is None or limit_node.expression is None:
            return SentinelSQLResult(
                verdict="BLOCKED",
                reason=f"Unbounded non-aggregated query blocked: add aggregation or LIMIT <= {MAX_ROW_LIMIT}.",
                original_sql=sql,
                blocked_rules=["UNBOUNDED_QUERY_BLOCKED"],
            )
        try:
            limit_val = int(limit_node.expression.name)
            if limit_val > MAX_ROW_LIMIT or limit_val <= 0:
                return SentinelSQLResult(
                    verdict="BLOCKED",
                    reason=f"Query LIMIT {limit_val} exceeds safe cap of {MAX_ROW_LIMIT} rows.",
                    original_sql=sql,
                    blocked_rules=["LIMIT_EXCEEDED"],
                )
        except ValueError:
            return SentinelSQLResult(
                verdict="BLOCKED",
                reason="LIMIT clause must be a positive integer constant.",
                original_sql=sql,
                blocked_rules=["INVALID_LIMIT"],
            )

    # Apply row-level security for Manager - Engineering
    rls_applied: str | None = None
    if role == UserRole.MANAGER_ENG:
        rls_applied = _inject_department_rls(ast, department="Engineering")

    safe_sql = ast.sql(dialect="duckdb")
    return SentinelSQLResult(
        verdict="ALLOWED",
        reason=(
            f"Query passed all SentinelSQL AST checks"
            + (f" with RLS enforced ({rls_applied})." if rls_applied else ".")
        ),
        original_sql=sql,
        executed_sql=safe_sql,
        rls_applied=rls_applied,
        blocked_rules=[],
    )
