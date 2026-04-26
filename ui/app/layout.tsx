import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "MCP DevProd Suite",
  description: "Natural-language tool router across GitHub, Jira and Confluence with audit log",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
