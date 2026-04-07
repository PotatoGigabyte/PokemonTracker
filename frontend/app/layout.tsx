import "./globals.css";

export const metadata = {
  title: "Pokemon Portfolio Tracker",
  description: "Inventory and profit dashboard",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
