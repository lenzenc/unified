import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Unified — Advisory Platform",
  description: "The operating platform for advisory firms and the clients they serve.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="h-full">
      <body className="min-h-full">{children}</body>
    </html>
  );
}
