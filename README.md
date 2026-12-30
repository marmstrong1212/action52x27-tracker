# Action52 tracker

Reads each challenger's public Letterboxd feed about once an hour, finds reviews with **#actionx527**, updates the tracker page and posts new reviews to Discord. Everything here is free.

## Set it up (about 20 minutes, best on a computer)

**1. Get a TMDB key.** Sign up at themoviedb.org, then go to Settings > API and request a key for personal use. Keep it private.

**2. Make a Discord webhook.** In your server, open the settings for #letterboxd-reviews, then Integrations > Webhooks > New Webhook > Copy Webhook URL. Keep it private too: anyone with that link can post to the channel. To send finished boards to #hall-of-fame instead, make a second one there.

**3. Create the project.** On github.com, choose New repository. Name it `action52-tracker`, make it **Public** (free pages need that) and create it.

**4. Store the private keys.** In the repository: Settings > Secrets and variables > Actions > New repository secret. Add each one with this exact name:

| Name | Value |
|---|---|
| `TMDB_KEY` | your TMDB key |
| `DISCORD_WEBHOOK` | the #letterboxd-reviews webhook |
| `DISCORD_HALL_WEBHOOK` | the #hall-of-fame webhook (optional) |

Never put these in a file.

**5. Turn on the page.** Settings > Pages > Source: **GitHub Actions**.

**6. Upload the files.** Unzip this folder. On the repository's Code tab choose "uploading an existing file", drag in everything **inside** the folder, then Commit changes.

The `.github` folder is hidden on some computers. On a Mac, press Cmd+Shift+. (period) in Finder to show it. If it doesn't upload, choose Add file > Create new file, name it `.github/workflows/update.yml`, and paste in the text of `workflow-copy.txt`.

**7. Watch it run.** Open the Actions tab. A green check means it worked, and the page address appears in the run. Yellow warnings name anyone whose feed couldn't be read.

## Running it

- **Add a challenger:** edit `challengers.csv` and add a line such as `Kelli Madden,kmadden80`. A full profile link works too.
- **Do it right away.** Letterboxd feeds only hold a person's 10 newest diary entries. Once the tracker has seen a review it is saved for good, but it can't see older ones.
- **Update now:** Actions > Update tracker > Run workflow.
- **Fix a prompt number:** the person can edit the review while it's among their 10 newest. Otherwise add a line to `corrections.csv` with the review link and the right number. Put `yes` under `ignore` to leave a review out, such as one that was deleted.
- **Add a missed film:** add a line to `missed_films.csv`. The `tmdb_id` is the number in the film's address on themoviedb.org, and dates look like `2027-01-05`.
- **Links at the top of the page:** fill in `post_url` and `discord_url` in `config.json`.

## How it counts

- The official hashtag is **#actionx527**. #action52x27 is accepted too, in case someone types the challenge name. Add others to `also_accept` in `config.json`.
- A film counts once per person in the rankings, even if they watch it twice.
- The first film for a prompt keeps the square. A repeated number, or a film already used for another prompt, is flagged on that person's page.
- "Hide prompt picks" leaves a film out only for the exact name its prompt asked for.
- Actors are the top 10 billed, plus anyone named in a prompt however small the part.
- Only films watched during 2027 count, using the watch date on Letterboxd.
- Reviews more than three days old are counted but not posted to Discord, and reviews marked as spoilers are posted without their text.
- The project is public, so the list of challengers, films, dates and ratings is too. Review text isn't saved.

## For the next year

Change the title, tag and dates in `config.json`, rewrite `prompts.json`, and set the three files in `data` back to `{}`.

Film data comes from TMDB. This product uses the TMDB API but is not endorsed or certified by TMDB. Map outlines are from Natural Earth.
