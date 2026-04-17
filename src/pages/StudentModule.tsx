import { useState, useRef } from 'react';
import { BarChart, Bar, CartesianGrid, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { Upload, FileDown, TrendingUp, Sparkles, BrainCircuit } from 'lucide-react';
import { useToast } from "@/hooks/use-toast";
import Papa from 'papaparse';
import { exportStudentReport } from '@/lib/pdfExport';

import { BASE_URL, getUserId } from '../config/api';

interface Student { name: string; subject: string; marks: number; maxMarks: number; attendance: number; studyHours: number; }
interface Result extends Student { prediction: number; risk: string; weak_subjects: string[]; suggestions: string[]; }

export default function StudentModule() {
  const { toast } = useToast();
  const [form, setForm] = useState<Student>({ name: '', subject: '', marks: 0, maxMarks: 0, attendance: 0, studyHours: 0 });
  const [results, setResults] = useState<Result[]>([]);
  const [selectedResult, setSelectedResult] = useState<Result | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fileRef = useRef<HTMLInputElement>(null);

  const addStudent = async () => {
    if (!form.name) return;
    
    // Advanced Frontend Validation (Real-time Guardrails)
    if (form.attendance > 100) {
      toast({ variant: "destructive", title: "Validation Error", description: "Attendance cannot exceed 100%" });
      return;
    }
    if (form.studyHours > 24) {
      toast({ variant: "destructive", title: "Validation Error", description: "Study hours cannot exceed 24 hours" });
      return;
    }
    if (form.marks > form.maxMarks) {
      toast({ variant: "destructive", title: "Validation Error", description: "Marks cannot exceed Max Marks" });
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const res = await fetch(`${BASE_URL}/predict/student`, {
        method: 'POST',
        headers: { 
          'Content-Type': 'application/json',
          'X-User-ID': getUserId()
        },
        body: JSON.stringify(form)
      });
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}));
        throw new Error(errData.detail || "Server not responding");
      }
      const newStudent = await res.json();
      console.log("Prediction API Response (addStudent):", newStudent);
      
      setForm({ name: '', subject: '', marks: 0, maxMarks: 0, attendance: 0, studyHours: 0 });
      setResults(prev => [...prev, newStudent]);
      setSelectedResult(newStudent);
    } catch (err) {
      console.error("Failed to predict student", err);
      setError("Server not responding");
    } finally {
      setLoading(false);
    }
  };

  const handleCSV = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith('.csv')) {
      toast({ variant: "destructive", title: "Invalid File", description: "Please upload a valid .csv file" });
      return;
    }

    setLoading(true);
    Papa.parse(file, {
      header: true,
      skipEmptyLines: true,
      complete: async (results) => {
        const findKey = (row: any, ...targets: string[]) => {
          const key = Object.keys(row).find(k => targets.some(t => k.toLowerCase().replace(/[\s_]/g, '') === t.toLowerCase().replace(/[\s_]/g, '')));
          return key ? row[key] : null;
        };

        const students = results.data.map((row: any) => {
          const name = findKey(row, 'name', 'studentname') || 'Student';
          const subject = findKey(row, 'subject', 'course') || 'General';
          const marks = findKey(row, 'marks', 'score');
          const maxMarks = findKey(row, 'maxmarks', 'max_marks', 'totalmarks') || 100;
          const attendance = findKey(row, 'attendance', 'presence') || 0;
          const studyHours = findKey(row, 'studyhours', 'study_hours', 'hours') || 0;

          if (marks === null || isNaN(+marks)) return null;

          return {
            name: String(name),
            subject: String(subject),
            marks: Number(marks),
            maxMarks: Number(maxMarks),
            attendance: Number(attendance),
            studyHours: Number(studyHours)
          };
        }).filter((s): s is Student => s !== null);

        if (students.length === 0) {
          toast({ variant: "destructive", title: "Error", description: "No valid student data found in CSV" });
          setLoading(false);
          return;
        }

        try {
          const res = await fetch(`${BASE_URL}/predict/student/batch`, {
            method: 'POST',
            headers: { 
              'Content-Type': 'application/json',
              'X-User-ID': getUserId()
            },
            body: JSON.stringify({ students })
          });
          
          if (!res.ok) throw new Error("Batch prediction failed");
          
          const newResults = await res.json();
          setResults(prev => [...prev, ...newResults]);
          setSelectedResult(newResults[newResults.length - 1]);
          toast({ title: "Success", description: `Processed ${newResults.length} students successfully` });
        } catch (err) {
          toast({ variant: "destructive", title: "Error", description: "Server failed to process batch" });
        } finally {
          setLoading(false);
        }
      },
      error: (error) => {
        toast({ variant: "destructive", title: "CSV Error", description: error.message });
        setLoading(false);
      }
    });
  };

  return (
    <div className="max-w-6xl mx-auto p-4 space-y-6 animate-fade-in-up">
      <div className="flex items-center gap-3 mb-2">
        <div className="w-10 h-10 rounded-xl bg-violet-500/20 flex items-center justify-center">
          <TrendingUp className="w-5 h-5 text-violet-400" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-foreground">Student Performance Prediction</h1>
          <p className="text-sm text-muted-foreground">Analyze and predict academic performance locally without permanence</p>
        </div>
      </div>

      {/* Input Form */}
      <div className="glass-card rounded-xl p-6 space-y-4">
        <h2 className="font-semibold text-foreground flex justify-between items-center">
          <span>Run Prediction Analysis</span>
          <span className="text-xs text-muted-foreground font-normal bg-muted px-2 py-1 rounded-md">Results vanish on refresh</span>
        </h2>
        <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
          <input placeholder="Name" value={form.name} onChange={e => setForm({...form, name: e.target.value})} className="px-3 py-2 rounded-lg bg-muted text-foreground text-sm border border-border focus:ring-2 focus:ring-primary/50 outline-none" />
          <input placeholder="Subject" value={form.subject} onChange={e => setForm({...form, subject: e.target.value})} className="px-3 py-2 rounded-lg bg-muted text-foreground text-sm border border-border focus:ring-2 focus:ring-primary/50 outline-none" />
          <input type="number" placeholder="Marks" value={form.marks || ''} onChange={e => setForm({...form, marks: +e.target.value})} className="px-3 py-2 rounded-lg bg-muted text-foreground text-sm border border-border focus:ring-2 focus:ring-primary/50 outline-none" />
          <input type="number" placeholder="Max Marks" value={form.maxMarks || ''} onChange={e => setForm({...form, maxMarks: +e.target.value})} className="px-3 py-2 rounded-lg bg-muted text-foreground text-sm border border-border focus:ring-2 focus:ring-primary/50 outline-none" />
          <input type="number" placeholder="Attendance %" value={form.attendance || ''} onChange={e => setForm({...form, attendance: +e.target.value})} className="px-3 py-2 rounded-lg bg-muted text-foreground text-sm border border-border focus:ring-2 focus:ring-primary/50 outline-none" />
          <input type="number" placeholder="Study Hrs" value={form.studyHours || ''} onChange={e => setForm({...form, studyHours: +e.target.value})} className="px-3 py-2 rounded-lg bg-muted text-foreground text-sm border border-border focus:ring-2 focus:ring-primary/50 outline-none" />
        </div>
        <div className="flex gap-3 flex-wrap">
          <button onClick={addStudent} disabled={loading} className="px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 transition disabled:opacity-50">
            {loading ? 'Executing AI Engine...' : 'Predict Performance'}
          </button>
          <button onClick={() => fileRef.current?.click()} className="px-4 py-2 rounded-lg border border-border text-foreground text-sm font-medium hover:bg-muted transition flex items-center gap-2">
            <Upload className="w-4 h-4" /> Batch Upload CSV
          </button>
          <input ref={fileRef} type="file" accept=".csv" onChange={handleCSV} className="hidden" />
          {results.length > 0 && (
             <button onClick={() => setResults([])} className="px-4 py-2 ml-auto rounded-lg border border-destructive/50 text-destructive text-sm font-medium hover:bg-destructive/10 transition">
               Clear All Session Results
             </button>
          )}
        </div>
        {error && <div className="text-sm font-medium text-rose-500 mt-2">{error}</div>}
      </div>

      {/* Results */}
      {results.length > 0 && (
        <div className="space-y-6">
          {/* Result Cards */}
          <div className="glass-card rounded-xl p-6">
            <h2 className="font-semibold text-foreground mb-4 opacity-75">Recent Predictions</h2>
            <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-3">
              {results.map((r, i) => (
                <button key={i} onClick={() => setSelectedResult(r)}
                  className={`text-left p-4 rounded-xl border transition-all ${selectedResult === r ? 'border-primary bg-primary/10 scale-[1.02]' : 'border-border hover:border-primary/40'}`}>
                  <div className="font-medium text-foreground truncate">{r.name}</div>
                  <div className="text-sm text-muted-foreground truncate">{r.subject}</div>
                   <div className="mt-2 flex items-center justify-between">
                    <div className="flex flex-col">
                       <span className="text-lg font-bold gradient-text">{r?.prediction?.toFixed(1) ?? '0.0'} <span className="text-sm font-normal text-muted-foreground">Pts</span></span>
                       <span className="text-xs text-muted-foreground">{r?.marks && r?.maxMarks ? ((r.marks / r.maxMarks) * 100).toFixed(1) : '0.0'}% | {r?.risk} Risk</span>
                    </div>
                    <span className={`text-xs px-2 py-1 rounded-full font-medium ${
                      r?.risk === 'Low' ? 'bg-emerald-500/20 text-emerald-400' :
                      r?.risk === 'Medium' ? 'bg-amber-500/20 text-amber-400' :
                      'bg-rose-500/20 text-rose-400'
                    }`}>{r?.risk} Risk</span>
                  </div>
                </button>
              ))}
            </div>
          </div>

          {/* Active Result Detailed View */}
          {selectedResult && (
            <div className="grid lg:grid-cols-2 gap-6 items-start">
              <div className="glass-card rounded-xl p-6 border border-primary/30 shadow-lg shadow-primary/5 flex flex-col h-full relative overflow-hidden animate-fade-in-up">
                {/* Decorative background glow */}
                <div className="absolute top-0 right-0 w-32 h-32 bg-primary/10 rounded-full blur-3xl pointer-events-none" />
                
                <div className="flex items-center justify-between mb-4 relative z-10">
                  <div>
                    <h2 className="text-xl font-bold text-primary flex items-center gap-2 mb-1">
                      <span className="text-2xl drop-shadow-md">🤖</span> AI Assessment
                    </h2>
                    <p className="text-sm text-muted-foreground">🔹 Performance Risk: {selectedResult.risk}</p>
                  </div>
                  <button onClick={() => exportStudentReport({ ...selectedResult, predictedScore: selectedResult?.prediction ?? 0, suggestions: selectedResult?.suggestions ?? [] })}
                    className="px-3 py-1.5 rounded-lg border border-border text-sm font-medium text-foreground hover:bg-muted transition flex items-center gap-2">
                    <FileDown className="w-4 h-4" /> Download PDF
                  </button>
                </div>

                <h3 className="text-sm font-semibold text-foreground mb-3 flex items-center gap-2 mt-2"><BrainCircuit className="w-4 h-4 text-primary" /> 🔹 AI Suggestions:</h3>
                <ul className="space-y-3 mb-2 flex-grow relative z-10">
                  {selectedResult?.suggestions?.length ? selectedResult.suggestions.map((s, i) => (
                    <li key={i} className="flex items-start gap-3 bg-muted/40 p-3 rounded-lg border border-border/50 text-sm">
                      <span className="text-primary font-bold mt-0.5 opacity-80">{i + 1}.</span> 
                      <span className="text-foreground leading-relaxed italic">"{s}"</span>
                    </li>
                  )) : (
                    <li className="text-sm text-muted-foreground italic">No specialized reasoning available</li>
                  )}
                </ul>
                {selectedResult?.weak_subjects?.length > 0 && (
                  <div className="mt-4 p-3 rounded-lg bg-rose-500/10 border border-rose-500/20 text-xs text-rose-400">
                    ⚠️ Vulnerability detected in: <strong>{selectedResult.weak_subjects.join(', ')}</strong>
                  </div>
                )}
              </div>

              {results.length > 1 && (
                  <div className="glass-card rounded-xl p-6 h-full">
                    <h2 className="font-semibold text-foreground mb-4">Class Distribution</h2>
                    <ResponsiveContainer width="100%" height={250}>
                      <BarChart data={results}>
                        <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" vertical={false} />
                        <XAxis dataKey="name" stroke="hsl(var(--muted-foreground))" fontSize={11} tickLine={false} />
                        <YAxis stroke="hsl(var(--muted-foreground))" fontSize={11} tickLine={false} axisLine={false} />
                        <Tooltip contentStyle={{ background: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: 8, color: 'hsl(var(--foreground))' }} />
                        <Bar dataKey="prediction" fill="hsl(250, 80%, 60%)" radius={[4,4,0,0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
