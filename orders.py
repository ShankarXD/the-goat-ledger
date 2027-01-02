"""The judge sent a film back: its lines, hook, closing question and title are written again by his commands. Numbers and names cannot change: a line that breaks that stays as it was."""
import re
import check,fresh,jury,numcheck,say as Y,speech
TRIES=3;FINE=set('because not no only last until except every nobody none neither but less more fewer'.split())   # harmless in a sentence that leads to the next one
def rework(J,n=None,log=print):
    """J: film as topics.py made it, changed in place. n: what the judge said, or None for a new film, which only gets the chain of questions. True: something is new"""
    B=J['beats'];w=(n or {}).get('new') or {};known={z for c in(J.get('who') or {},J.get('clubs') or {}) for q in c.values() for f in('n','full','from') for z in Y.plain(q.get(f) or '').split() if len(z)>2}
    facts=lambda b:' . '.join([str(b.get('say','')),*(str(b[k]) for k in('label','sub','txt','line','text') if b.get(k)),*(str(b[k].get('txt')) for k in('a','b') if isinstance(b.get(k),dict)),*(str(r.get('txt')) for r in b.get('rows') or [])])
    allf=' . '.join([*map(facts,B),J['title'],J['caption']['title'],J['caption']['text']]);N=set(Y.names(allf,known))|known;T=set(Y.tokens(allf))
    told=f"""was made and the judge sent it back: {n['score']} of 100, it needs 90. A stranger leaves: {n.get('leaves','')}
HIS COMMANDS (do everything that words can do; the pictures follow the words):
- """+'\n- '.join(n['commands'])+f"""
His ideas, only if true and better: words on the first picture "{w.get('hook_on_screen','')}", first spoken line "{w.get('first_line','')}", ending "{w.get('ending','')}".""" if n else 'is written. Now it gets the thing that keeps people watching.'
    words=sum(len(str(b.get('say','')).split()) for b in B);room=max(3,min(12,round((165-words)/max(1,len(B)))))
    p=f"""A sports film of 50 to 60 seconds, "{J['title']}", {told}
{jury.CHAIN}
How to do that here: the facts stay in their lines. In front of a fact stands the answer to what was open; behind it, in the same line, a few words that open the next question ("... but that is not the number people fight about.", "And the other one? Oh, it gets ugly."). They may only point at what really comes in the next line, never claim something new.
Write the narration again: a sharper first line that makes a sports fan argue at once, each line leading into the next, the biggest number as late as possible, a closing question people really want to answer. Sound like a real American fan telling a friend. About 145 to 165 words in all, now {words}.
Strict: one line for each old line, same order, each at most {room} words longer than the old one. Every number, name and year stays as it is and in the same order in its line; no new fact, number, name, record or reason. Do not change who has more. Say soccer, never football, unless it is the American game. No "today" or "yesterday". Never ask for likes, shares, tags or follows.
"""+'\n'.join(f"{i+1}. ({b['kind']}) {b.get('say','')}" for i,b in enumerate(B))+f"""

hook = words on the first picture, at most 5 words and 26 letters, in normal writing (only names with a capital letter), now: {J['hook']}
The last line (ask) is short, 4 to 9 words, and throws the question of the first line back with what is known now, so the film runs straight into its start again; never an empty "what did we forget?".
ask = words on the last picture, at most 30 letters, ends with ?, now: {J['ask']}
title = first line of the text under the film, at most 90 letters, now: {J['caption']['title']}"""
    a,m=jury.ask([dict(text=p)],jury._o(lines=dict(type='array',items=jury._s),hook=jury._s,ask=jury._s,title=jury._s),.8,big=True,wait=300);L=a['lines']
    if len(L)!=len(B): log('rework: wrong number of lines');return False
    nums=lambda s:[round(x[0],3) for x in numcheck.read(fresh.plain(speech.spell(s)))]
    def bad(new,old,b,free):
        nn,on=Y.names(new,known),Y.names(old,known)
        if not new or len(new.split())>len(old.split())+room+2: return 'length'
        if not(numcheck.true(new,facts(b)+(' . '+allf if free else ''))): return 'figures'
        if (not set(nn)<=N) if free else nn!=on: return 'names'
        if not free and nums(new)!=nums(old): return 'numbers'
        if any(z in Y.HARD-FINE and z not in T for z in Y.tokens(new)): return 'claim'
        for r in(fresh.BAN,fresh.WHEN,fresh.WORN,r'[*_#\[\]{}<>]|\b(subscribe|follow|share|comment|like this)\b'):
            if re.search(r,new,re.I): return 'words'
        if re.search(r'\bfootball',new,re.I) and not re.search(r'\bfootball',old,re.I): return 'football'
    tidy=lambda s:re.sub(r'\s+',' ',str(s).replace('—',', ').replace('–','-').replace('’',"'").replace('“','').replace('”','').replace('"','')).replace(' ,',',').strip();k=0;keep=[dict(b) for b in B];old=dict(J,caption=dict(J['caption']))
    for b,x in zip(B,map(tidy,L)):
        if b['kind']=='wait' or not b.get('say') or x==b['say']: continue
        e=bad(x,b['say'],b,b['kind'] in('hook','ask'))
        if e: log('  kept:',b['say'][:60],'|',e,'|',x[:60])
        else: b['say']=x;k+=1
    r0=tidy(a['hook']).rstrip('.!');h,q,t=r0.upper(),tidy(a['ask']).upper(),tidy(a['title'])
    if len(h)<=26 and len(h.split())<=5 and not bad(r0,J['hook'].capitalize(),B[0],True): B[0]['text']=J['hook']=h;k+=1
    if len(q)<=30 and q.endswith('?') and not re.search(r'\d',q) and not bad(q.capitalize(),J['ask'].capitalize(),B[-1],True): B[-1]['text']=J['ask']=q
    if 20<len(t)<=95 and not bad(t,J['caption']['title'],dict(),True):
        c=J['caption'];c['text']=c['text'].replace(c['title'],t,1);c['title']=t
    e=check.film(J)
    if e: log('rework not good enough:',e);J.update(old);B[:]=keep;return False
    J['seed']=(J['seed']+7919*(n['tries'] if n else 0))%10**6;log(f'written again ({m}): {k} lines new');return k>0
if __name__=='__main__':
    import json,sys
    f=f'out/{sys.argv[1]}.json';J=json.load(open(f));n=json.load(open('state.json')).get('judge',{}).get(J['topic'])
    if rework(J,n): json.dump(J,open(f,'w'),ensure_ascii=False,indent=1)
