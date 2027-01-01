import type { Metadata } from "next";
import Link from "next/link";

import "./globals.css";

export const metadata: Metadata = {
  title: { default: "SafeBuy GH", template: "%s | SafeBuy GH" },
  description: "Buyer protection for social media shopping in Ghana.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en-GH">
      <body>
        <header className="site-header">
          <Link href="/" className="brand">
            SafeBuy GH
          </Link>
          <Link href="/status">Status</Link>
        </header>
        <main>{children}</main>
      </body>
    </html>
  );
}
