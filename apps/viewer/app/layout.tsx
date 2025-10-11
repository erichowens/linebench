import "./globals.css";
export const metadata = { title: 'LineBench Viewer', description: 'Evaluation viewer' };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen">
        <header className="glass sticky top-0 z-10 px-4 py-3 mb-2">
          <div className="max-w-7xl mx-auto flex items-center justify-between">
            <strong className="tracking-wide">LineBench</strong>
            <a className="text-accent" href="/evaluation.json">evaluation.json</a>
          </div>
        </header>
        <div className="max-w-7xl mx-auto px-4">
          {children}
        </div>
      </body>
    </html>
  );
}
