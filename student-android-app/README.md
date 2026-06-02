# Smart Attendance - Android Tablet Wrapper App

This project is a native Android wrapper app built using **CapacitorJS**. It packages the student portal assets into a standard Android Studio project.

## 📱 Hardware ID & MAC Address on Android
Android prevents apps from reading raw hardware MAC addresses for security reasons. 
To bypass this constraint seamlessly, this app:
1. Automatically detects it is running on an Android device.
2. Generates a **persistent, unique Device UUID** (e.g., `ad:00:1a2b:3c4d:5e6f`) stored locally on the tablet.
3. Uses this Device UUID as the "MAC Address" for registration and attendance verification.

When registering this Android tablet, simply input its generated Device ID (found in the student portal after launching) into the **MAC Address** field of the Admin Portal.

---

## 🛠️ How to Build the Android APK

To build the installer (`.apk` file) for your Android tablet, follow these steps:

### Prerequisite
* Install [Android Studio](https://developer.android.com/studio) on your computer.

### Step 1: Open the Project in Android Studio
1. Launch Android Studio.
2. Select **Open an Existing Project**.
3. Navigate to the project directory:
   `C:\Users\dhruv\.gemini\antigravity-ide\scratch\android-app\android`
4. Wait for Android Studio to sync the Gradle build files.

### Step 2: Build the APK
1. In Android Studio, go to the top menu and select:
   **Build -> Build Bundle(s) / APK(s) -> Build APK(s)**
2. Wait a moment for Gradle to compile the app.
3. Once the build finishes, a notification will appear on the bottom-right. Click **locate** to open the folder containing your new `app-debug.apk` file.

### Step 3: Install on your Tablet
1. Copy the `app-debug.apk` file to your tablet (via USB cable, Google Drive, or email).
2. On the tablet, open a File Manager and tap the `.apk` file to install it.
3. *Note:* If prompted, allow installations from "unknown sources" or your file manager.

---

## 🔄 Syncing Frontend Changes
If you make future edits to the HTML/JS files in the `www/` folder, synchronize those updates to the native project by running this command in the terminal inside `android-app`:
```bash
npx cap sync
```
Then rebuild the APK in Android Studio.
