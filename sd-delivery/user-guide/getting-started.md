---
sidebar_position: 1
title: Getting started — first login
---

# Getting started — first login

The very first time you open SD Delivery, you'll go through three
short steps before reaching the main screen:

1. **Enter the server code** (tells the app which company server
   to talk to)
2. **Log in** with your username and password
3. *(Optional)* **Pick your user** if multiple people share the
   phone

After that, the app downloads your data and you're ready to work.

## Login flow

```mermaid
flowchart TD
    A[Open app] --> B{Server code<br/>saved?}
    B -- No --> C[Enter server code]
    B -- Yes --> D{Multi-user<br/>device?}
    C --> E{Server<br/>accepted?}
    E -- No --> F[Show error<br/>retry]
    F --> C
    E -- Yes --> D
    D -- No --> G[Username + password]
    D -- Yes --> H[Pick user from list]
    H --> I[Enter password]
    G --> J{Credentials<br/>valid?}
    I --> J
    J -- No --> K[Show error<br/>retry]
    K --> G
    J -- Yes --> L[Download data<br/>first sync]
    L --> M[Home screen]
    style C fill:#ffd
    style G fill:#ffd
    style I fill:#ffd
    style L fill:#dfd
    style M fill:#dfd
```

## Step 1 — Server code

The first screen is **Server check**. It asks for a short code
(usually 4–8 characters) that uniquely identifies your company's
server.

1. Tap the `Server code` field
2. Type the code exactly as your supervisor or office gave it to you
3. Tap **Continue**

💡 The server code is case-sensitive. `ABC123` and `abc123` are
different.

💡 You only enter the server code **once per device**. After that,
the app remembers it. If you uninstall the app or switch phones,
you'll have to enter it again.

⚠️ If you see **"Server not found"** or **"Cannot connect"**:
- Check that the phone has internet (try opening a webpage)
- Check the code character-by-character (`O` vs `0`, `I` vs `1`)
- Ask the office to confirm the code — it may have changed
- Some companies require Wi-Fi at this step because the server
  blocks mobile carriers; try a Wi-Fi network

## Step 2 — Login

Once the server is accepted, the **Login** screen appears with two
fields:

1. Type your `Username` (also called login or user name)
2. Type your `Password`
3. Tap **Login**

The eye icon next to the password field shows or hides what you
typed — useful for double-checking before submitting.

⚠️ If you see **"Invalid username or password"**:
- Make sure there's no accidental space at the start or end
- Passwords are case-sensitive
- Caps Lock may be on; re-type carefully
- After several failed attempts, the account may be temporarily
  locked. Contact your supervisor

⚠️ If you see **"Account is blocked"** or **"User is disabled"**:
- Your supervisor has disabled this account
- Contact the office to re-enable it

## Step 3 — Pick your user (multi-user devices)

Some teams share one phone between multiple expeditors or drivers.
When the previous user logs out, their account stays on the device
so the next person can switch in without re-entering the server
code.

After login on a shared device, you'll see a **list of saved
users**:

1. Tap your name in the list
2. Enter your password
3. Tap **Continue**

💡 To remove yourself from the saved-users list, log out fully
from **More → Settings → Log out**.

## What happens after login

After a successful login the app does several things automatically:

1. **Downloads your assigned route** — clients you should visit
   today
2. **Downloads the product catalog** — every item you can sell
3. **Downloads pricing, stock, and client balances**
4. **Opens the Home screen** — your dashboard for the day

The first sync after login can take **3–10 minutes** depending on
how much data your company has. Don't close the app during this
time. See [Synchronization](./synchronization.md) for details.

## Logging out

To log out:

1. Tap **More** in the bottom navigation
2. Tap **Settings**
3. Scroll to the bottom and tap **Log out**
4. Confirm by tapping **Yes**

⚠️ **Before you log out**, make sure your day has been
synchronized. If you have unsent orders, payments, or returns on
the device and you log out (or uninstall), that data is **lost
permanently**. Sync first — then log out.

## Next step

[App overview — menus and navigation](./app-overview.md)
