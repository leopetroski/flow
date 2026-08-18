import { NextRequest, NextResponse } from "next/server";

export async function GET(request: NextRequest) {
  try {
    // For local development, we'll return a mock response
    // In production on Vercel, the /api/live.py Python serverless function will handle this
    
    const poolAddress = process.env.CAPITAL_FLOW_POOL_ADDRESS || "0xb4cb800910b228ed3d0834cf79d697127bbb00e5";
    const baseRpcUrl = process.env.BASE_RPC_URL || "https://mainnet.base.org";
    
    // Mock response for local dev - in production, Vercel will route to api/live.py
    const response = {
      status: "degraded",
      chain: "base",
      chainId: 8453,
      observedAt: new Date().toISOString(),
      blockNumber: null,
      pool: {
        address: poolAddress,
        token0: "WETH",
        token1: "USDC",
        fee: null,
        liquidity: null,
        sqrtPriceX96: null,
      },
      quality: {
        live: false,
        missingFields: [
          "Note: In local dev, full live observation requires Python module and Base RPC connectivity. This endpoint mocks the structure. Deploy to Vercel for production live data.",
        ],
      },
    };

    return NextResponse.json(response, { status: 200 });
  } catch (error) {
    return NextResponse.json(
      {
        status: "error",
        chain: "base",
        chainId: null,
        observedAt: new Date().toISOString(),
        error: error instanceof Error ? error.message : "Unknown error",
      },
      { status: 500 }
    );
  }
}
