# Favorites

Plugin for [fman.io](https://fman.io) that gives you the ability to setup a list of favorite directories to go to.

You can install this plugin by pressing `<shift+cmd+p>` to open the command pallet. Then type `install plugin`. Look for the `favorite` plugin and select it.

After restarting **fman**, you will have the ability to set favorite directories, go to them, set path shorteners, remove path shorteners, remove favorites, and set/go to four directory locations kept in memory.

## Usage

### HotKeys Set

<Shift+f> - Set a new Favorite directory. This makes the current directory in the active pane a favorite directory.

<Ctrl+f> - Remove a Favorite Directory.

<Ctrl+0> - Go to a Favorite Directory.

<Ctrl+1> - Pop up first previous directory.

<Ctrl+2> - Pop up second previous directory.

<Ctrl+3> - Pop up third previous directory.

<Ctrl+4> - Pop up fourth previous directory.

<Ctrl+5> - Pop up fifth previous directory.

<Ctrl+6> - Pop up sixth previous directory.

<Ctrl+7> - Pop up seventh previous directory.

<Ctrl+8> - Pop up the eighth previous directory.

<Cmd+1> - Set the first directory memory to the current panel's directory.

<Cmd+2> - Set the second directory memory to the current panel's directory.

<Cmd+3> - Set the third directory memory to the current panel's directory.

<Cmd+4> - Set the fourth directory memory to the current panel's directory.

<Alt+1> - Set the current panel to go to the first directory memory location.

<Alt+2> - Set the current panel to go to the second directory memory location.

<Alt+3> - Set the current panel to go to the third directory memory location.

<Alt+4> - Set the current panel to go to the fourth directory memory location.

### Windows Hot Directory Shortcuts

On Windows, use <Ctrl+Shift+1> through <Ctrl+Shift+4> to set hot directory slots 1-4, and <Alt+1> through <Alt+4> to visit those slots. fman stores these shortcuts as `Digit1` through `Digit4`, which identify the physical number-row keys instead of the characters produced by the active keyboard layout. This keeps the shortcuts consistent when you change layouts. Other shortcuts keep their existing names.

### Commands

`Go To Favorite` - This command will display a list of favorites by their assigned names for the user to choose from. As you type letters in the name, the list is shortened. Once one is selected, the current panel is moved to that directory.

`Copy To Favorite` and `Move To Favorite` - These commands let you choose a local favorite as the destination for the selected files and folders. After you choose a favorite, fman's usual copy or move confirmation prompt appears. FTP favorites are not listed because they need a login step before they can be transfer destinations.

`Show Favorites Panel` - Opens an extra pane with Favorites, Layouts, and recently visited directories. Press Enter or double-click an entry to open it, Escape or Backspace to close the pane, and Tab or Shift+Tab to switch panes. History is kept in memory and is lost when fman closes. The mounted panel is not restored after an fman restart, as defined by fman++.

When the `FMAN_FTPClient` plugin is installed, the command `Toggle FTP In Favorites` is available in the command palette. It switches the `show_ftp` setting in `Favorites Settings.json` on or off (off by default). When enabled, `Go To Favorite` (`Ctrl+0`) also lists FTP bookmarks as `FTP: <alias>` and active connections as `FTP open: <server>`. Selecting a bookmark opens its default path; selecting an active connection returns to its last visited path. The toggle command is hidden when the FTP plugin is not installed.

`Open Layout` - This command shows a list of saved layouts by name, with the built-in `Home` layout (two panes in your home folder) first. When you pick one, panes are added or removed until the window has the saved number of directory panes, each pane restores its saved folders, custom tab names and active tab, and the saved pane gets the focus. Layouts saved before tab names were supported still open with one unnamed tab per pane. The Favorites panel is never counted, saved or removed. Restoring multiple tabs and names requires fman++ with the renamable-tabs API; older fman builds open one folder per pane.

`Remove Favorite Directory` - This command will remove the selected favorite directory.

`Delete Layout` - This command removes the selected saved layout.

`Set Favorite Directory` - This command sets the currently highlighted directory as a favorite. If the path contains a shortener's path, then it will be shortened to that shorener's name in double brackets.

`Save Layout` - After you opened or saved a layout, this command first offers `Overwrite existing: <name>` for that layout and `Create new layout`; otherwise it asks for a name. It saves every directory pane's tabs, custom tab names and active tab, along with which pane has the focus. Saving under an existing name replaces that layout. Folders are shortened with your shorteners like favorites are. This requires fman++ with the renamable-tabs API; older fman builds keep saving one folder per pane.

`Set Shorten Directory` - This command asks the user for a shortener name and creates a new shortener to that directory. Access via command palette (`Shift+Cmd+P` or `Shift+Ctrl+P`) and type "Set Shorten Directory".

`Remove Shortener Directory` - This command removes a shortener directory from the shortener list. It then expands the shortener in all the favorites that had that shortener. Access via command palette and type "Remove Shortener Directory".

`Go to hot dir` - This command set the current panel to the directory store in the memory location specified in the dirNum argument. The default is 0.

`Set hot dir` - This command set the current panel to the directory store in the memory location 1 specified in the dirNum argument. The default is 0.

`List All Hotdirs` - This command displays all currently set hot directories in an alert dialog, showing their indices and full paths. Shows "Not set" for empty slots.

`Clear Hotdirs` - This command clears all hot directories, resetting them to their default state. All hot directory slots will be cleared and the changes are saved persistently.

`pop directory` - This command pops to the previous directory.

### Files Created and Used

`~/.favoritedirs` - This file contains all of your favorite directories. Each line is the assigned name, a "|" symbol, and the path to the directory. If the path contains a directory in the `~/.shorenerdirs` file, then the path is removed and a placeholder is inserted instead.

`~/.shortenerdirs` - This file contains all the shortener directories and their names. It is in the same format as the `~/.favoritedirs` file. Once you create this file, copy it to your Dropbox location and link it back to this location. Now you can share your favorites between systems.

`Favorites Layouts (<OS>).json` - This file in fman's `Plugins/User/Settings` folder holds the saved layouts. Each entry is keyed by layout name and lists the active folder for each pane (`panes`), the 0-based index of the focused pane (`focus`), each pane's tab locations (`tabs`), the 0-based active-tab index for each pane (`active_tabs`), and, when available, each tab's custom name (`tab_names`). Older layouts without names continue to load with unnamed tabs. It is a fman settings file so that fman++ Settings Sync can carry it between computers once Settings Sync supports it; until then layouts stay on each computer.

`Favorites Settings.json` - `last_layout` holds the name of the layout you last opened or saved, which `Save Layout` offers to overwrite. It is kept across fman restarts.

`~/.favoritepairs` - The favorite pairs of older versions. The first time the new version runs, every pair is copied once into the layouts file as a two-pane layout. The plugin no longer writes this file and leaves it in place for other tools that read it.

`~/.hotdirs` - This file contains the four hot directory paths that persist across fman restarts. Each line contains one directory path corresponding to hot directory slots 0-3.

### How to Use Shortener Directories

Shortener directories are a powerful feature that allows you to create portable favorites that work across different systems. Here's how to use them:

**Step 1: Set up a shortener directory**

1. Navigate to a parent directory (e.g., `/Users/yourname/Dropbox`)
2. Open the command palette (`Shift+Cmd+P` or `Shift+Ctrl+P`)
3. Type "Set Shorten Directory" and select it
4. Enter a shortener name (e.g., "Dropbox")

**Step 2: Create favorites within the shortener**

- Any favorites you create in subdirectories of your shortener will automatically use the shortener notation
- Instead of storing `/Users/yourname/Dropbox/Projects/MyApp`, it stores `{{Dropbox}}/Projects/MyApp`

**Step 3: Share across systems**

- Copy your `~/.shortenerdirs` and `~/.favoritedirs` files to other systems
- Set up the same shortener names pointing to the equivalent directories on each system
- Your favorites will automatically work on all systems

**Managing shorteners:**

- Use "Remove Shortener Directory" from the command palette to delete a shortener
- When you remove a shortener, all favorites using it are automatically expanded to full paths

### Suggested Usage

Once you install the plugin, set up your shortener directories. I setup one for each of my Dropbox locations. Then, create your favorites in the shorteners subdirectories. Once you have the favorites setup, move your `~/.favoritedirs` to your Dropbox location you want and link to the original location and name. On the second system, setup the same shortener file using the same names and link the synced favoritedirs file to the normal location. Now you can go to the favorite directories inside these shortener directories easily! They also automatically update when you add new ones.

You can also save and restore directory locations in the hot directory memory. There are four hot directory locations that persist across fman restarts. Very useful for saving frequently accessed locations that you want to quickly return to. Use the hotkeys to set and navigate to these locations, or use the command palette to list or clear all hot directories.

### Features

- The ability to set a favorite directory.
- The ability to go to a favorite directory.
- A pane listing favorites, layouts, and recent directory history.
- Save the current panes (any number), every tab's folder and custom name, active tabs and the focused pane as a named layout when fman++ provides the renamable-tabs API; otherwise save one folder per pane.
- Open a saved layout, restoring its folders, tab names and active tabs when supported, and adding or removing panes as needed. Layouts saved before tab names were supported open with one unnamed tab per pane.
- Remove a favorite directory.
- Delete a saved layout.
- Set up directories as shorteners with a name. Then all paths under that directory will be set to the shortener's name and expanded to that path when going to it. This gives the ability to share favorites between system just using the paths in common.
- There are four persistent hot directory locations that can be easily recalled and persist across fman restarts. Store from any panel and restore to any panel.
- List all hot directories with their current paths in a formatted display.
- Clear all hot directories at once to reset them to defaults.
- The ability to backtrack previously visited directories. Not panel specific.
