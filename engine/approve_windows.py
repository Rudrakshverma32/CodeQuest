"""One local desktop decision per coding job. Never accept approval over HTTP."""
import json, re, sys, tkinter as tk
from tkinter.scrolledtext import ScrolledText
request=json.loads(sys.stdin.buffer.read())
window=tk.Tk()
window.title('CodeQuest | Review before running')
window.geometry('760x600')
window.minsize(520,360)
window.attributes('-topmost',True)
tk.Label(window,text='Run '+request['language']+' on this computer?',font=('Segoe UI',15,'bold')).pack(pady=10)
tk.Label(window,text='This code can access your files and network. Only approve code you wrote and trust.\nApproval covers this run or the test cases in this submission.',fg='#972112',wraplength=490).pack()
bar=tk.Frame(window);bar.pack(side='bottom',pady=12)
approved=False
def allow():
    global approved
    approved=True
    window.destroy()
cancel=tk.Button(bar,text='Cancel',command=window.destroy,width=16);cancel.pack(side='left',padx=8)
run_button=tk.Button(bar,text='Run trusted code',command=allow,width=22)
run_button.pack(side='left',padx=8)
# A review hint only. A source pattern cannot enforce isolation.
if request['language'] in ('python','science') and any(
        re.search(r'\b(?:from|import)\s+(?:socket|subprocess|ctypes|requests|urllib)\b', source)
        for source in request['files'].values()):
    run_button.config(state='disabled')
    reviewed=tk.BooleanVar()
    tk.Checkbutton(window,text='I reviewed the system or network imports and trust this code.',
                   variable=reviewed,command=lambda:run_button.config(
                       state='normal' if reviewed.get() else 'disabled')).pack()
view=ScrolledText(window,font=('Consolas',10),wrap='word')
view.pack(expand=True,fill='both',padx=12,pady=6)
for name,src in request['files'].items():
    view.insert('end','--- '+name+' ---\n'+src+'\n\n')
view.insert('end','--- Input ---\n'+request['input'])
view.config(state='disabled')
cancel.focus_set()
window.bind('<Escape>',lambda event:window.destroy())
window.after(120000,window.destroy)
window.mainloop()
sys.exit(0 if approved else 2)
