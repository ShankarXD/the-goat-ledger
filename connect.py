"""One-time connect for The GOAT Ledger. You copy two keys, this puts them into GitHub's secret store. Nothing is shown on screen or saved on this Mac."""
import getpass,json,re,subprocess,sys,time,urllib.parse
R='ShankarXD/the-goat-ledger';NAME='The GOAT Ledger';A='https://graph.facebook.com/v25.0'
MUST={'pages_show_list','pages_read_engagement','pages_manage_posts'}
MORE={'instagram_basic','instagram_content_publish','instagram_manage_insights','read_insights','business_management'}
def api(p,**d):
    # the key goes in through standard input, so it never shows in the list of running programs
    r=subprocess.run(['curl','-sS','-m','90','-K','-'],input=f'url = "{A}/{p}"\nget\n'+''.join(f'data = "{k}={urllib.parse.quote(str(v),safe="")}"\n' for k,v in d.items()),capture_output=True,text=True)
    try: return json.loads(r.stdout)
    except ValueError: return {}
def gh(*a,**k): return subprocess.run(['gh',*a],capture_output=True,text=True,**k)
def page(u): subprocess.run(['open',u])
def copied(text,ok):
    """takes what was just copied, then empties the clipboard"""
    input(text+'\n\nWhen it is copied, come back here and press Enter (no need to paste). ')
    v=subprocess.run(['pbpaste'],capture_output=True,text=True).stdout.strip()
    while not ok(v):
        v=getpass.getpass('That does not look like the right key. Copy it again, paste it here (it stays invisible) and press Enter.\nJust Enter = stop: ').strip()
        if not v: sys.exit('Stopped. You can start this again any time.')
    subprocess.run(['pbcopy'],input='',text=True);return v
def secret(n,v):
    if gh('secret','set',n,'-R',R,input=v).returncode: sys.exit('GitHub did not accept the key. Please run this again.')
token=lambda v:v.startswith('EAA') and len(v)>=60 and not any(c.isspace() for c in v)
def main():
    print(f'\n=== {NAME}: connect ===\nThree short steps, about three minutes.\n')
    if gh('auth','status').returncode: sys.exit('This Mac is not signed in to GitHub yet. Type  gh auth login  in Terminal once, then start this again.')
    if gh('repo','view',R).returncode: sys.exit(f'The project {R} is not on GitHub yet.')
    have=[x['name'] for x in json.loads(gh('secret','list','-R',R,'--json','name').stdout or '[]')]
    if 'GEMINI_API_KEY' not in have or input('STEP 1: the voice already has a key. Press Enter to keep it, or type n for a new one: ').strip().lower()=='n':
        page('https://aistudio.google.com/apikey')
        secret('GEMINI_API_KEY',copied('STEP 1: the voice. In the page that just opened, press "Create API key" (free, no card needed) and copy the key.',lambda v:len(v)>=30 and not v.startswith('EAA') and not any(c.isspace() for c in v)));print('Saved.')
    page('https://developers.facebook.com/tools/explorer/')
    ask=(f'\nSTEP 2: the Page. In the Facebook page that just opened:\n  - under "Permissions" these should be ticked: {", ".join(sorted(MUST|MORE))}\n  - press "Generate Access Token"\n  - choose "Edit settings", tick {NAME} (and its Instagram account), leave your other pages ticked\n  - then copy the token with the copy button',token)
    while True:
        t=copied(*ask);who=api('me',access_token=t,fields='id,name');err=(who.get('error') or {}).get('message','no answer from Facebook, please try again') if not who.get('id') else ''
        got={x['permission'] for x in api('me/permissions',access_token=t).get('data',[]) if x.get('status')=='granted'}
        if not err and got and not MUST-got: break
        if err: print('\nFacebook says:',re.sub(r'EAA\w+','[key]',err))
        elif not got: print(f'\nThat key belongs to the Page "{who.get("name")}", but your own key is needed.\nOn the Facebook page, open the box "User or Page" on the right and choose "User Token" (get user access token).')
        else: print('\nThese permissions are missing: '+', '.join(sorted(MUST-got))+'. Add them under "Permissions".')
        ask=('\nPress "Generate Access Token" again, copy the new key.',token)
    if MORE-got: print('\nGood to have, but not ticked:',', '.join(sorted(MORE-got)),'\nWithout the instagram ones nothing can go to Instagram.')
    e=api('debug_token',input_token=t,access_token=t).get('data',{}).get('expires_at',1)
    if e and e-time.time()<20*86400:
        subprocess.run(['pbcopy'],input=t,text=True);page('https://developers.facebook.com/tools/debug/accesstoken/')
        t=copied('\nSTEP 3: make it last. In the page that just opened: paste (Cmd+V), press "Debug", scroll down,\npress "Extend Access Token", then copy the NEW, longer token.',lambda v:token(v) and v!=t)
    P=[p for p in api('me/accounts',limit=100,fields='id,name,access_token,instagram_business_account{username}',access_token=t).get('data',[]) if p.get('name','').strip().lower()==NAME.lower()]
    if len(P)!=1: sys.exit(f'I cannot see {"exactly one" if P else "a"} Page called "{NAME}". Create it, or press "Generate Access Token" again, choose "Edit settings" and tick it. Then start this again.')
    p=P[0];secret('FB_PAGE_ID',p['id']);secret('FB_PAGE_TOKEN',p['access_token']);print(f'\n{NAME} is connected.')
    ig=(p.get('instagram_business_account') or {}).get('username')
    print(f'Instagram: @{ig} is linked, everything goes there too.' if ig else 'Instagram: not linked to the Page yet. Facebook starts now. Link a professional Instagram account to the Page and it joins by itself\n(if it does not within a day, start this again).')
    # the 20 minute timer that wakes the robot; without it GitHub's own clock is used, which is less punctual
    if gh('api','-X','PUT',f'repos/{R}/environments/clock','-F','wait_timer=20').returncode: print('\nPlease set it by hand: GitHub > Settings > Environments > clock > Wait timer 20 minutes.')
    ok=[gh('workflow','run',w,'-R',R).returncode==0 for w in('post.yml','clock.yml')]
    print('\nAll set. The robot is awake and posts at the next time in its timetable. You can close this window.' if all(ok) else '\nThe keys are saved. The robot could not be started from here, it wakes up by itself within two hours.')
if __name__=='__main__':
    try: main()
    except KeyboardInterrupt: print('\nStopped. You can start this again any time.')
