export const metadata = { title: 'LineBench Viewer', description: 'Evaluation viewer' };
export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}