A DAD gallery downloader script

by hat

dedicated to ulala9

Last updated: December 10, 2026

Please use this tool responsibly. The images you download are not public domain. If you do not have permission to reupload, do not reupload. This is for your personal archive only.

It's slow. Keep rooting it on while it works.

Files are saved [submission number]_[original file name]. Submissions marked explicit are saved in their own folder.

There is an index page for the user under /archive/username/index.html. Click each thumbnail to see the full submission details and comments.

Run "python3 main.py [usernumber]" to download your favorite dad's gallery. Their usernumber is in the URL of their profile

The script will automatically exit if a previously downloaded image is found. Use the -f option (ex: "python3 main.py 13688 -f"), the script will keep moving past any already downloaded files without redownloading them. Use this if something breaks during your last download session and the full gallery wasn't completed.

If you'd like to overwrite the files use -o. This might be useful if you want to refresh saved comments since your last download.

The -b option will rebuild the user's index page. Use it if you aren't completing the full download.