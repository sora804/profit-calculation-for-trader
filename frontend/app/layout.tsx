import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import { AuthProvider } from "@/components/AuthProvider";
import { AuthStatusBar } from "@/components/AuthStatusBar";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "越境EC利益計算",
  description: "仕入れと販売から利益を計算する",
};

/**
 * 全ページ共通の枠。ログイン状態の共有と、上部の状態表示を付ける。
 * @param props children 各ページの中身
 * @returns html全体のJSX
 */
export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="ja" className={`${geistSans.variable} ${geistMono.variable}`}>
      <body>
        <AuthProvider>
          <AuthStatusBar />
          {children}
        </AuthProvider>
      </body>
    </html>
  );
}
