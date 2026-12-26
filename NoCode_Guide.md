# No-Code Scraping with Octoparse or ParseHub

Button names and free-plan limits change between versions, so follow the app if it differs.

## Octoparse
1. Install Octoparse, sign in and create a new task with `https://books.toscrape.com/`.
2. Start auto-detection of page data, then check that each row is one book.
3. Keep title, price and link. For the rating, capture the `class` attribute of the star element.
4. Turn on pagination and select the **next** link.
5. Run the task on your computer and export to CSV.

## ParseHub
1. Install ParseHub and create a project with the same URL.
2. Use **Select** to click a book title, then a second title so all are selected.
3. Use **Relative Select** to link each title to its price.
4. Add a **Select** for the **next** link with a **Click** action that repeats the current template.
5. Test, run, and download the CSV.

## For your submission
Save the exported file as `data/raw/books_nocode.csv` and add screenshots of your own run.
