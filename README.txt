MEDITATION PHOTO BOOTH - Miracle of Mind
=========================================
Plays the Miracle of Mind video full screen, quietly takes a photo with the laptop camera during the
meditation, and shows a white Polaroid with the photo and the red Miracle of Mind logo below it.

WHAT YOU NEED
- A laptop with a camera and Google Chrome (Microsoft Edge also works on Windows)
- Python 3
    Mac:     usually already installed. If not, get it from https://www.python.org/downloads/
    Windows: install from https://www.python.org/downloads/ and TICK "Add python.exe to PATH"
- The logo file:   assets/MiracleofMind_App_Logo.png  (printed on the Polaroid)
- The video file:  English - Miracle of Mind Experience 720p.mp4
  Put it in THIS folder (next to server.py) or in the folder one level up. It is not included here (large file).

HOW TO RUN
  Mac:      double-click  start.command
            (first time, if blocked: right-click > Open > Open.
             If it will not open at all: open Terminal in this folder and run   python3 server.py )
  Windows:  double-click  start.bat
            (if Windows SmartScreen warns: More info > Run anyway)
  Chrome opens at http://localhost:8765 . Click Allow when it asks for the camera (first time only).
  Keep the black launcher window open while the booth is in use; close it (or Ctrl+C) to stop.

FOR EACH PARTICIPANT
  1. They type their name (optional - only used in the saved file name) and press "Begin meditation".
  2. The video plays full screen. During the meditation the camera switches on briefly and takes the photo.
  3. When the meditation ends the Polaroid is created straight away (the one-word question is switched off).
  4. The Polaroid appears. Print button prints it. The booth resets by itself after 2 minutes.
  Photos are saved in the "photos" folder here: the Polaroid (.png, for printing) and the original (.jpg).

TIMINGS (click the small gear at the bottom right of the start screen)
  Times are positions in the video, mm:ss.
    Video starts at    0:00   (start of the video)
    Photo taken at     9:49   (1 minute before the meditation ends)
    Stop video at     13:49   (end of the video)
  "Quick test" has its own fixed times (not the settings above): starts at 9:37, takes the photo at 9:51, then skips to the last 15 seconds of the video.

TROUBLESHOOTING
  Camera blocked      Click the camera icon in Chrome's address bar > Allow, then try again.
  Video not found     Check the file name above and that it sits next to server.py.
  "Port already in use"  The booth is already running - just open http://localhost:8765
  Skip the print dialog  Start Chrome in kiosk-printing mode (ask for help).
