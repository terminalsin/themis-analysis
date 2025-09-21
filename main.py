"""
Legacy main.py - now replaced by organized structure.

For the new organized structure, use:
- worker.py: Run the Temporal worker
- client.py: Example client usage
- src/: Organized source code

To run the new system:
1. Start Temporal server: temporal server start-dev
2. Run worker: python worker.py
3. Run client: python client.py

Or use the client programmatically:
    from client import VideoAnalysisClient
    client = await VideoAnalysisClient.create()
    report = await client.upload_and_analyze("compressed.mp4")
"""

import asyncio
from client import VideoAnalysisClient


async def main():
    """Simple example using the new organized structure."""
    print("Starting video analysis with new organized structure...")
    print("\nChoose an option:")
    print("1. Upload and analyze a new file")
    print("2. Analyze a previously uploaded file")
    print("3. Use default previously uploaded file")

    choice = input("\nEnter your choice (1/2/3): ").strip()

    client = await VideoAnalysisClient.create()

    try:
        if choice == "1":
            # Upload and analyze a new file
            file_path = input(
                "Enter file path (or press Enter for 'compressed.mp4'): "
            ).strip()
            if not file_path:
                file_path = "compressed.mp4"

            print(f"Uploading and analyzing: {file_path}")
            report = await client.upload_and_analyze(file_path)

        elif choice == "2":
            # Use a custom file ID
            file_id = input("Enter the file ID (e.g., files/abc123): ").strip()
            if not file_id:
                print("No file ID provided. Exiting.")
                return

            print(f"Analyzing previously uploaded file: {file_id}")
            report = await client.analyze_file(file_id)

        elif choice == "3":
            # Use default previously uploaded file
            default_file_id = "files/9r8vu2tje7kc"  # From the last successful upload
            print(f"Using default previously uploaded file: {default_file_id}")
            report = await client.analyze_file(default_file_id)

        else:
            print("Invalid choice. Please run again and select 1, 2, or 3.")
            return

        # Display results
        print("\n" + "=" * 50)
        print("ANALYSIS REPORT")
        print("=" * 50)
        print(f"Resolution: {report['resolution']}")
        print(f"Resolution Details: {report['resolution_details']}")

        print(f"\nTimeline Events ({len(report['timeline'])}):")
        for i, event in enumerate(report["timeline"], 1):
            print(f"  {i}. {event['timestamp']}: {event['description']}")

        print(f"\nParties Involved ({len(report['parties'])}):")
        for i, party in enumerate(report["parties"], 1):
            fault_status = "at fault" if party["at_fault"] else "not at fault"
            print(f"  {i}. {party['party']} - {fault_status}")

    except Exception as e:
        print(f"\nAnalysis failed: {e}")
        print("Make sure the Temporal worker is running: python worker.py")
        print("\nTroubleshooting:")
        print("- Check if Temporal server is running: temporal server start-dev")
        print("- Verify the worker is running: python worker.py")
        print("- For file ID issues, try uploading a new file (option 1)")


if __name__ == "__main__":
    asyncio.run(main())
