# Offline Communicator

A simple, fully offline application for writing text messages and recording voice memos. This application is designed to run on a single computer without any internet, Wi-Fi, or Bluetooth connection.

You can leave messages for yourself or for others who use the same computer. You can also use the Import/Export feature to share your messages and voice memos with a friend via a USB stick.

## Requirements

- **Python 3:** You must have Python 3 installed on your computer. You can check if you have it by opening a terminal or command prompt and typing `python --version` or `python3 --version`.

## How to Set Up and Run

Follow these instructions to get the application running for the first time. You will need to use the command line (Terminal on macOS/Linux, Command Prompt or PowerShell on Windows).

**Step 1: Unzip the Project**

Unzip the folder containing this application to a location you can easily find, like your Desktop or Documents folder.

**Step 2: Open the Project Folder in the Terminal**

Navigate into the application's folder using the `cd` command. For example, if you unzipped it to your Desktop, you might type:
```bash
cd Desktop/offline-communicator
```

**Step 3: Install Dependencies**

This application requires the Flask library. Install it by running the following command:
```bash
pip install -r requirements.txt
```
*(Note: Depending on your system, you may need to use `pip3` instead of `pip`)*

**Step 4: Initialize the Database**

Before you run the app for the first time, you need to create the database file. Run this command:
```bash
# On macOS/Linux
FLASK_APP=app.py flask init-db

# On Windows Command Prompt
set FLASK_APP=app.py
flask init-db

# On Windows PowerShell
$env:FLASK_APP = "app.py"
flask init-db
```
You should see a message saying "Initialized the database." You only need to do this once.

**Step 5: Run the Application**

Now you can start the application by running:
```bash
python app.py
```
*(Note: You may need to use `python3` instead of `python`)*

You will see some output in the terminal, including a line that says `Running on http://127.0.0.1:5000`.

**Step 6: Open in Your Browser**

Open your web browser (like Firefox, Chrome, or Edge) and go to the following address:
```
http://127.0.0.1:5000
```
The Offline Communicator application should now be visible and ready to use! To stop the application, go back to the terminal and press `Ctrl+C`.

## How to Use the Application

- **Text Messages:** Write a message in the text box on the left and click "Send Message". Your message will appear in the history below.
- **Voice Memos:** Use the buttons on the right to record a voice memo. You will need to grant your browser permission to use your microphone.
  1. Click "Start Recording".
  2. Click "Stop Recording" when you are finished.
  3. Click "Upload Memo" to save it.
- **Sharing Data (Import/Export):**
  - **To Export:** Click the "Export All Data" button. This will download a file named `communicator_export.zip`. You can save this file to a USB drive to give to a friend.
  - **To Import:** Click "Choose File", select a `communic-ator_export.zip` file that a friend gave you, and then click "Import Data". The page will reload, and you will see your friend's messages and memos mixed in with your own.
