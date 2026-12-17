import type { Metadata } from "next";
import "./globals.css";
import { AppProvider } from "@/context/AppContext";
import { Navbar } from "@/components/Navbar";
import { QuickHelpWidget } from "@/components/QuickHelpWidget";

export const metadata: Metadata = {
  title: "Kaveri PeopleOps — Employee & HR Workbench",
  description:
    "Human-friendly HR workspace for Kaveri Digital Group (BazaarX, LogiFlow, BrandCraft)",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="min-h-screen antialiased">
        <AppProvider>
          <Navbar />
          <main className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8 py-7 pb-20">
            {children}
          </main>
          <QuickHelpWidget />
        </AppProvider>
      </body>
    </html>
  );
}
