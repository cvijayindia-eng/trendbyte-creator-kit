"""TrendByte Creator Kit: free local planning and editing. No upload or music retrieval."""
import argparse, json, pathlib, re, subprocess, urllib.request, unittest

def plan(topic, language, audience, model=None):
    topic=topic.strip(); audience=audience.strip()
    if not topic or not audience: raise ValueError("Topic and audience are required")
    if language not in ("ta","en"): raise ValueError("Choose ta or en")
    if language=="ta":
        beats=[f"{topic} பற்றி ஒரு பயனுள்ள தகவல்!", f"{audience} கவனிக்க வேண்டிய ஒரு பிரச்சினையை விளக்கவும்.", "உங்களுடைய அனுபவத்திலிருந்து ஒரு உதாரணத்தைச் சேர்க்கவும்.", "ஒரு நடைமுறை தீர்வை காட்டுங்கள்.", "இது பயனுள்ளதாக இருந்தால் உங்கள் கருத்தைப் பகிருங்கள்."]
    else:
        beats=[f"A practical tip about {topic}.",f"Explain one real problem for {audience}.","Show one example from your own experience.","Demonstrate one practical solution.","Invite viewers to share a question or feedback."]
    draft={"topic":topic,"language":language,"audience":audience,"title":f"{topic} | TrendByte #Shorts","description":f"Original educational short about {topic}. For {audience}. Verify claims and add your own example before publishing.","beats":[{"start":i*6,"end":(i+1)*6,"text":v} for i,v in enumerate(beats)],"source":"offline planning template","approved":False}
    if model:
        prompt=f"Make an original 30 second {language} script about {topic} for {audience}. Five short lines, one per six seconds. No copyrighted lyrics, clips, claims of earnings, invented facts or citations. Return only 5 lines."
        request=urllib.request.Request("http://127.0.0.1:11434/api/generate",data=json.dumps({"model":model,"prompt":prompt,"stream":False}).encode(),headers={"Content-Type":"application/json"})
        with urllib.request.urlopen(request,timeout=120) as response: lines=[x.strip() for x in json.load(response)["response"].splitlines() if x.strip()]
        if len(lines)!=5: raise ValueError("Model must produce five lines. Review and retry.")
        draft["beats"]=[{"start":i*6,"end":(i+1)*6,"text":v} for i,v in enumerate(lines)]
        draft["source"]="local Ollama draft; editorial verification required"
    return draft

def timestamp(seconds):
    return f"{seconds//3600:02d}:{seconds//60%60:02d}:{seconds%60:02d},000"

def srt(draft):
    return "\n\n".join(f"{i+1}\n{timestamp(b['start'])} --> {timestamp(b['end'])}\n{b['text']}" for i,b in enumerate(draft["beats"]))+"\n"

def render(source, destination, duration, rights):
    if not rights: raise ValueError("Confirm that you own or have permission to use the footage and audio")
    if not 1<=duration<=60: raise ValueError("Duration must be 1–60 seconds")
    source=pathlib.Path(source); destination=pathlib.Path(destination)
    if not source.is_file() or source.resolve()==destination.resolve(): raise ValueError("Use an existing source and separate output")
    if destination.exists(): raise ValueError("Output already exists")
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-i",str(source),"-t",str(duration),"-vf","scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1","-c:v","libx264","-pix_fmt","yuv420p","-an","-movflags","+faststart","-n",str(destination)],check=True)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sub=ap.add_subparsers(dest="cmd",required=True)
    p=sub.add_parser("plan"); p.add_argument("--topic",required=True); p.add_argument("--language",choices=["ta","en"],default="ta"); p.add_argument("--audience",required=True); p.add_argument("--model"); p.add_argument("--out",required=True)
    v=sub.add_parser("render"); v.add_argument("--source",required=True); v.add_argument("--out",required=True); v.add_argument("--duration",type=int,default=30); v.add_argument("--rights-confirmed",action="store_true")
    args=ap.parse_args()
    if args.cmd=="render": render(args.source,args.out,args.duration,args.rights_confirmed); return
    directory=pathlib.Path(args.out); directory.mkdir(parents=True,exist_ok=False)
    draft=plan(args.topic,args.language,args.audience,args.model)
    (directory/"draft.json").write_text(json.dumps(draft,ensure_ascii=False,indent=2),encoding="utf-8")
    (directory/"captions-draft.srt").write_text(srt(draft),encoding="utf-8")
    (directory/"review.txt").write_text("DRAFT ONLY\nVerify facts, captions, permissions, original visuals, accessibility, AI disclosure and audience settings. Add a human-created example. Confirm timing against finished narration. No automatic uploading.\n")
if __name__=="__main__": main()
