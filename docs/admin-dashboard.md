# Admin dashboard

`https://www.coderystack.com/admin` shows Google Analytics (visitors, countries, pages, sources, devices, and a minute-by-minute log for any day)
and Search Console (keywords, clicks, positions) in one place. Only the emails in `ADMIN_EMAILS` can open it.
Signing in gives the dashboard read-only access to both services for one hour; nothing is stored on the server.

## One-time setup

Do steps 1 to 4 signed in to Google with the account you will use for the dashboard.

1. **Turn on the APIs.** In [Google Cloud](https://console.cloud.google.com/) create or pick a project, then enable
   [Google Analytics Data API](https://console.cloud.google.com/apis/library/analyticsdata.googleapis.com) and
   [Google Search Console API](https://console.cloud.google.com/apis/library/searchconsole.googleapis.com).
2. **Set up the sign-in screen.** In [Google Auth Platform](https://console.cloud.google.com/auth/overview) choose
   *External*, leave it in *Testing*, and add your email under *Audience > Test users*. Google shows an
   "app isn't verified" notice when you sign in; that is expected for a private app.
3. **Create the credentials.** Under *Clients* create a *Web application* with these authorised redirect URIs:
   - `https://www.coderystack.com/admin/callback`
   - `http://localhost:4321/admin/callback`
4. **Check your access.** The same Google account needs at least *Viewer* on the property in
   [Analytics](https://analytics.google.com/) (Admin > Property access management) and must be a user of
   coderystack.com in [Search Console](https://search.google.com/search-console). If the site isn't in Search Console
   yet, add and verify it; keywords start collecting from then.
5. **Add the settings** in Vercel (Project > Settings > Environment Variables), then redeploy. For local use put the
   same lines in `.env`, which git ignores.

| Name | Value |
| :-- | :-- |
| `GOOGLE_CLIENT_ID` | From step 3 |
| `GOOGLE_CLIENT_SECRET` | From step 3 |
| `ADMIN_EMAILS` | Allowed Google accounts, separated by commas |
| `GA_PROPERTY_ID` | The number in Analytics under Admin > Property details (not the `G-…` ID) |

## Good to know

- The dashboard works on `www.coderystack.com` and on localhost, not on Vercel preview addresses.
- The minute-by-minute log shows device, city, page and where the visit came from, not who the visitor is. The same person appears again for each
  minute and page they visit. Google can take a day or more to add recent visits to it; the last 30 minutes are live.
- Google never says which search a particular visitor made. For visits from Google, the log lists that day's known searches
  for the same page and device after "maybe".
- Google hides very rare searches, so keyword clicks can add up to less than the total. The page says by how much.
- agency.coderystack.com has no Analytics tag, so its visitors are not counted.
