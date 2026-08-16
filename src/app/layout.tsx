import type {Metadata} from "next";import {Nunito_Sans} from "next/font/google";import "./globals.css";
const nunito=Nunito_Sans({subsets:["latin"],variable:"--font-ui"});
export const metadata:Metadata={title:{default:"Treasure Hunter","template":"%s · Treasure Hunter"},description:"Explore portfolio risk across a living world of liquidity islands."};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="en"><body className={nunito.variable}>{children}</body></html>}
