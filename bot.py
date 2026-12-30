async def download_yt(url, out, quality="2160"):
    base_cmd = ["yt-dlp", "--no-playlist", "--no-check-certificates", "--user-agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36", "--extractor-args", "youtube:player_client=android", "-o", out, url]
    # Pehle 4K try karo
    cmd1 = ["yt-dlp", "-f", f"bestvideo[height<={quality}]+bestaudio/best[height<={quality}]/best", "--merge-output-format", "mp4"] + base_cmd[1:]
    # Agar upar wala base_cmd double ho jaye to ye simple wala use karo
    cmd1 = ["yt-dlp", "-f", f"bestvideo[height<={quality}]+bestaudio/best[height<={quality}]/best", "--merge-output-format", "mp4", "--no-playlist", "--user-agent", "Mozilla/5.0", "-o", out, url]
    ok = await asyncio.to_thread(run, cmd1)
    if ok and os.path.exists(out):
        return True
    cmd2 = ["yt-dlp", "-f", "best", "--merge-output-format", "mp4", "--no-playlist", "--user-agent", "Mozilla/5.0", "-o", out, url]
    return await asyncio.to_thread(run, cmd2)
