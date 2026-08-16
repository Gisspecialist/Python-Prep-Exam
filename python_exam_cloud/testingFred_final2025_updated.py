import re, tkinter as tk
from tkinter import messagebox,filedialog,ttk
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
class QuizApp:
    def __init__(self,root):
        self.root=root;root.title('Quiz Creator');root.geometry('760x650');self.questions=[];self.results=[];self.setup_ui()
    def setup_ui(self):
        tk.Label(self.root,text='Question:').pack();self.question_entry=tk.Entry(self.root,width=80);self.question_entry.pack()
        self.options=[]
        for i in range(4):
            f=tk.Frame(self.root);f.pack();tk.Label(f,text=f'Option {chr(65+i)}:',width=10).pack(side=tk.LEFT);e=tk.Entry(f,width=65);e.pack(side=tk.LEFT);self.options.append(e)
        self.correct_answer=tk.StringVar(value='A');tk.Label(self.root,text='Correct Answer:').pack();tk.OptionMenu(self.root,self.correct_answer,'A','B','C','D').pack()
        tk.Label(self.root,text='Explanation:').pack();self.explanation_entry=tk.Entry(self.root,width=80);self.explanation_entry.pack()
        f=tk.Frame(self.root);f.pack(pady=10)
        for t,cmd in [('Add Question',self.add_question),('Export Quiz (TXT)',self.export_quiz_txt),('Import Quiz',self.import_quiz),('New',self.new_quiz),('Close',self.root.quit)]:tk.Button(f,text=t,command=cmd).pack(side=tk.LEFT,padx=4)
    def add_question(self):
        q=self.question_entry.get().strip();opts=[x.get().strip() for x in self.options];exp=self.explanation_entry.get().strip()
        if not q or any(not x for x in opts):messagebox.showerror('Error','Question and all four options are required.');return
        self.questions.append({'question':q,'options':opts,'correct':self.correct_answer.get(),'explanation':exp});self.clear_fields()
    def clear_fields(self):
        self.question_entry.delete(0,tk.END);[x.delete(0,tk.END) for x in self.options];self.explanation_entry.delete(0,tk.END)
    def export_quiz_txt(self):
        p=filedialog.asksaveasfilename(defaultextension='.txt',filetypes=[('Text Files','*.txt')]);
        if not p:return
        with open(p,'w',encoding='utf-8') as f:
            for n,q in enumerate(self.questions,1):
                f.write(f'{n}. {q["question"]}\n');[f.write(f'   {chr(65+i)}. {o}\n') for i,o in enumerate(q['options'])];f.write(f'   Correct Answer: {q["correct"]}\n   Explanation: {q["explanation"]}\n\n')
    def import_quiz(self):
        p=filedialog.askopenfilename(filetypes=[('Text Files','*.txt')]);
        if not p:return
        self.questions=[];cur=None;opts=[];correct='';exp=''
        for raw in open(p,encoding='utf-8'):
            line=raw.strip()
            if not line:continue
            if re.match(r'\d+\. ',line):
                if cur:self.questions.append({'question':cur,'options':opts,'correct':correct,'explanation':exp})
                cur=line.split('. ',1)[1];opts=[];correct='';exp=''
            elif line.startswith('Correct Answer:'):correct=line.split(':',1)[1].strip()
            elif line.startswith('Explanation:'):exp=line.split(':',1)[1].strip()
            elif re.match(r'[A-D]\. ',line):opts.append(line.split('. ',1)[1].strip())
        if cur:self.questions.append({'question':cur,'options':opts,'correct':correct,'explanation':exp})
        messagebox.showinfo('Imported',f'{len(self.questions)} questions imported.');self.launch_quiz_window()
    def launch_quiz_window(self):
        if not self.questions:messagebox.showerror('Error','No questions to display.');return
        w=tk.Toplevel(self.root);w.title('Take Quiz');w.geometry('850x650');idx=tk.IntVar(value=0);sel=tk.StringVar(value='');answers=['']*len(self.questions)
        ql=tk.Label(w,text='',wraplength=760,font=('Arial',14,'bold'),justify='left');ql.pack(padx=25,pady=20,anchor='w');rbs=[]
        for i in range(4):
            rb=tk.Radiobutton(w,text='',variable=sel,value=chr(65+i),font=('Arial',12),anchor='w',justify='left',wraplength=730);rb.pack(fill=tk.X,padx=25,pady=4);rbs.append(rb)
        info=tk.Label(w);info.pack();prog=ttk.Progressbar(w,length=650);prog.pack(pady=8)
        def save():
            if sel.get() in 'ABCD':answers[idx.get()]=sel.get()
        def load():
            i=idx.get();q=self.questions[i];ql.config(text=f'{i+1}. {q["question"]}');sel.set(answers[i]);
            for b in rbs:b.config(text='',state='disabled')
            for j,o in enumerate(q['options'][:4]):rbs[j].config(text=f'{chr(65+j)}. {o}',state='normal')
            info.config(text=f'Question {i+1}/{len(self.questions)} | Answered {sum(bool(a) for a in answers)}');prog['value']=(i+1)/len(self.questions)*100;prev.config(state='normal' if i else 'disabled');nxt.config(state='normal' if i<len(self.questions)-1 else 'disabled')
        def go(delta):save();idx.set(idx.get()+delta);load()
        def overview():
            save();o=tk.Toplevel(w);o.title('Overview / Go To');o.geometry('720x520');tree=ttk.Treeview(o,columns=('q','status','ans','text'),show='headings')
            for col,title,width in [('q','Question',70),('status','Status',90),('ans','A/B/C/D',80),('text','Question preview',450)]:tree.heading(col,text=title);tree.column(col,width=width)
            tree.pack(fill=tk.BOTH,expand=True,padx=10,pady=10)
            for i,q in enumerate(self.questions):tree.insert('',tk.END,iid=str(i),values=(i+1,'Answered' if answers[i] else 'Unanswered',answers[i] or '-',q['question'][:90]))
            v=tk.StringVar(value='A');f=tk.Frame(o);f.pack();ttk.Combobox(f,textvariable=v,values=['A','B','C','D',''],width=5,state='readonly').pack(side=tk.LEFT)
            def apply():
                if not tree.selection():return
                j=int(tree.selection()[0]);answers[j]=v.get();tree.item(str(j),values=(j+1,'Answered' if answers[j] else 'Unanswered',answers[j] or '-',self.questions[j]['question'][:90]))
            tk.Button(f,text='Change selection',command=apply).pack(side=tk.LEFT,padx=5)
            def jump(e=None):
                if not tree.selection():return
                idx.set(int(tree.selection()[0]));o.destroy();load()
            tk.Button(o,text='Go To Selected Question',command=jump).pack(pady=8);tree.bind('<Double-1>',jump)
        def submit():
            save();
            if not messagebox.askyesno('Submit','Submit the full exam?'):return
            self.results=[];score=0
            for i,q in enumerate(self.questions):
                score+=answers[i]==q['correct'];self.results.append({'question':q['question'],'options':q['options'],'user_answer':answers[i],'correct_answer':q['correct'],'explanation':q.get('explanation','')})
            messagebox.showinfo('Score',f'{score}/{len(self.questions)} ({score/len(self.questions)*100:.2f}%)');self.generate_pdf_report(score,len(self.questions))
        f=tk.Frame(w);f.pack(pady=15);prev=tk.Button(f,text='← Previous',command=lambda:go(-1));prev.pack(side=tk.LEFT,padx=5);nxt=tk.Button(f,text='Next →',command=lambda:go(1));nxt.pack(side=tk.LEFT,padx=5);tk.Button(f,text='Overview / Go To',command=overview).pack(side=tk.LEFT,padx=5);tk.Button(f,text='Submit Exam',command=submit).pack(side=tk.LEFT,padx=5);load()
    def generate_pdf_report(self,score,total):
        p=filedialog.asksaveasfilename(defaultextension='.pdf',filetypes=[('PDF Files','*.pdf')]);
        if not p:return
        c=canvas.Canvas(p,pagesize=letter);W,H=letter;sty=getSampleStyleSheet()['Normal'];sty.fontSize=9;sty.leading=11;c.setFont('Helvetica-Bold',16);c.drawCentredString(W/2,H-40,'Quiz Results');c.setFont('Helvetica',12);c.drawCentredString(W/2,H-62,f'Final Score: {score}/{total} ({score/total*100:.2f}%)');y=H-90
        for n,r in enumerate(self.results,1):
            if y<130:c.showPage();y=H-50
            for text,bold in [(f'{n}. {r["question"]}',True)]:
                pp=Paragraph(('<b>'+text+'</b>') if bold else text,sty);pp.wrapOn(c,W-90,80);pp.drawOn(c,45,y-pp.height);y-=pp.height+5
            for i,opt in enumerate(r['options']):
                lab=chr(65+i);c.setFillColor(colors.green if lab==r['user_answer']==r['correct_answer'] else colors.red if lab==r['user_answer'] else colors.blue if lab==r['correct_answer'] else colors.black);pp=Paragraph(f'{lab}. {opt}',sty);pp.wrapOn(c,W-110,60);pp.drawOn(c,60,y-pp.height);y-=pp.height+2
            c.setFillColor(colors.black);pp=Paragraph(f'<b>Explanation:</b> {r["explanation"]}',sty);pp.wrapOn(c,W-110,80);pp.drawOn(c,60,y-pp.height);y-=pp.height+10
        c.save()
    def new_quiz(self):self.questions=[];self.clear_fields()
if __name__=='__main__':root=tk.Tk();QuizApp(root);root.mainloop()
