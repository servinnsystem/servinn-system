# Private document storage

Firestore remains the application database. Supabase stores uploaded file bytes only.

Create a private bucket named `servinn-private` (Public bucket off), with a 5 MB
file limit and allowed MIME types `image/jpeg,image/png,application/pdf`.

Set these variables in Render Environment and in your local `.env` if local
development should access the same files:

```
SUPABASE_URL=https://your-project-ref.supabase.co
SUPABASE_SECRET_KEY=your-private-server-secret
SUPABASE_STORAGE_BUCKET=servinn-private
```

Use the modern `sb_secret_` key. Never commit it, paste it into chat, or put it
in HTML or JavaScript. Keep the bucket private. Data API need not be enabled.
Both URL and secret must be configured together. With neither set, development
continues using `private_uploads`. Partial configuration fails instead of silently
saving documents on temporary disk.

Commit and push the code, then wait for Render to deploy that commit. Re-upload
a document through Documents & corrections and open it through the authorized
account or administrator page. Restart/redeploy and confirm it still opens.
The server retrieves the private object only after the existing view checks access.

Existing local uploads are not transferred automatically. Preserve the local
`private_uploads` directory and any backups. Missing originals must be restored
or re-uploaded by their owners; Firestore metadata does not contain file bytes.
Do not upload identity documents to GitHub. This change does not persist the
separate SQLite administrator/session database on Render Free.
