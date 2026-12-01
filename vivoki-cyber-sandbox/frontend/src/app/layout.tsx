import './globals.css';
import type {Metadata} from 'next';
export const metadata:Metadata={title:'Vivoki | Security Assessment Sandbox',description:'Cybersecurity and compliance incident simulation'};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="en"><body>{children}</body></html>}
