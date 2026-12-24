
import asyncio
import soundcard as sc
import numpy as np
import websockets

# Audio configuration
SAMPLE_RATE = 48000
CHANNELS = 2
CHUNK_DURATION = 0.1
CHUNK_FRAMES = int(SAMPLE_RATE * CHUNK_DURATION)
PORT = 8765

connected_clients = set()


async def handle_client(websocket):
    connected_clients.add(websocket)

    print(f"Phone connected! Total clients: {len(connected_clients)}")

    try:
        await websocket.wait_closed()
    finally:
        connected_clients.discard(websocket)
        print("Client disconnected!")


async def stream_audio(speaker):

    print("Starting continuous audio recorder...")

    # Open recorder only once
    with speaker.recorder(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS
    ) as recorder:

        print("Continuous recording started!")

        while True:

            # Continuously capture the next audio chunk
            audio = await asyncio.to_thread(
                recorder.record,
                numframes=CHUNK_FRAMES
            )

            # No need to send if nobody is connected
            if not connected_clients:
                continue

            # Convert float audio to 16-bit PCM
            audio = np.clip(audio, -1.0, 1.0)
            audio = (audio * 32767).astype(np.int16)

            audio_bytes = audio.tobytes()

            # Take a fixed snapshot of connected clients
            clients = list(connected_clients)

            results = await asyncio.gather(
                *[client.send(audio_bytes) for client in clients],
                return_exceptions=True
            )

            # Remove disconnected clients
            for client, result in zip(clients, results):
                if isinstance(result, Exception):
                    connected_clients.discard(client)
                    print(f"Client send error: {result}")


async def main():

    microphones = sc.all_microphones(include_loopback=True)

    speaker = next(
        (mic for mic in microphones if mic.isloopback),
        None
    )

    if speaker is None:
        print("No loopback device found!")
        return

    print(f"Using device: {speaker.name}")

    async with websockets.serve(
        handle_client,
        "0.0.0.0",
        PORT,
        max_size=None
    ):

        print(f"\nSoundBridge server running on port {PORT}")
        print("Waiting for Android phone connection...")

        await stream_audio(speaker)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer stopped!")
