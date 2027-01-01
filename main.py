"""Mobile / WebAssembly / Android Entry Point for BOUNCE RESCUE."""
import asyncio
from bounce_rescue import BounceRescueGame


async def main():
    game = BounceRescueGame()
    await game.run_async()


if __name__ == "__main__":
    asyncio.run(main())
