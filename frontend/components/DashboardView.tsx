"use client";
import { useState } from "react";
import { motion } from "framer-motion";
import { Shield, AlertTriangle, FileText, GitBranch, BarChart3, FileCheck, ChevronDown, ChevronUp, Sparkles, TrendingUp } from "lucide-react";
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, LineChart, Line, CartesianGrid } from "recharts";

const SEVERITY_COLORS: Record<string, string> = { CRITICAL: "#dc2626", HIGH: "#f97316", MEDIUM: "#eab308", LOW: "#22c55e" };

function AnimatedCounter({ value, suffix = "" }: { value: number; suffix?: string }) {
  return <motion.span initial={{ opacity: 0 }} animate={{ opacity: 1 }}>{value}{suffix}</motion.span>;
}

function PostureGauge({ score, label, isRisk = false }: { score: number; label: string; isRisk?: boolean }) {
  // If it's a risk gauge: 100 = Red, 0 = Green
  // If it's a posture gauge: 100 = Green, 0 = Red
  const color = isRisk 
    ? (score >= 80 ? "#dc2626" : score >= 50 ? "#f97316" : score >= 20 ? "#eab308" : "#22c55e")
    : (score >= 80 ? "#22c55e" : score >= 50 ? "#eab308" : score >= 20 ? "#f97316" : "#dc2626");
    
  return (
    <div className="flex flex-col items-center">
      <div className="relative w-32 h-32">
        <svg viewBox="0 0 100 100" className="w-full h-full -rotate-90">
          <circle cx="50" cy="50" r="42" fill="none" stroke="#e5e0db" strokeWidth="8" />
          <motion.circle cx="50" cy="50" r="42" fill="none" stroke={color} strokeWidth="8" strokeLinecap="round"
            strokeDasharray={`${score * 2.64} 264`} initial={{ strokeDasharray: "0 264" }}
            animate={{ strokeDasharray: `${score * 2.64} 264` }} transition={{ duration: 1.5, ease: "easeOut" }} />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-2xl font-bold" style={{ color }}>{score}</span>
          <span className="text-xs text-[#6b7280]">%</span>
        </div>
      </div>
      <span className="text-sm font-medium text-[#1e1b4b] mt-2">{label}</span>
    </div>
  );
}

function FindingCard({ finding, index }: { finding: any; index: number }) {
  const [open, setOpen] = useState(false);
  const ai = finding.ai_analysis || {};
  return (
    <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: index * 0.05 }}
      className="rounded-xl border border-[#e5e0db] bg-white overflow-hidden hover:shadow-md transition-shadow">
      <button onClick={() => setOpen(!open)} className="w-full p-4 flex items-center gap-4 text-left">
        <div className={`w-3 h-3 rounded-full shrink-0`} style={{ backgroundColor: SEVERITY_COLORS[finding.severity] || "#6b7280" }} />
        <div className="flex-1 min-w-0">
          <div className="font-semibold text-[#1e1b4b] text-sm">{finding.title}</div>
          <div className="text-xs text-[#6b7280] mt-0.5 truncate">{finding.resource}</div>
        </div>
        <span className={`px-2 py-1 rounded-md text-xs font-bold text-white shrink-0`} style={{ backgroundColor: SEVERITY_COLORS[finding.severity] }}>{finding.severity}</span>
        <div className="flex flex-col items-center shrink-0"><span className="text-[9px] text-[#9ca3af] uppercase tracking-wide">Confidence</span><span className="text-xs font-semibold text-[#6b7280]">{Math.round(finding.confidence * 100)}%</span></div>
        {open ? <ChevronUp className="w-4 h-4 text-[#6b7280]" /> : <ChevronDown className="w-4 h-4 text-[#6b7280]" />}
      </button>
      {open && (
        <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: "auto", opacity: 1 }} className="px-4 pb-4 border-t border-[#f5f0eb]">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mt-3 text-xs">
            <div className="p-3 rounded-lg bg-[#faf7f2]"><span className="font-semibold text-[#1e1b4b] block mb-1">Evidence</span><span className="text-[#6b7280]">{finding.evidence}</span></div>
            <div className="p-3 rounded-lg bg-[#faf7f2]"><span className="font-semibold text-[#1e1b4b] block mb-1">Category</span><span className="text-[#6b7280]">{finding.category}</span></div>
            <div className="p-3 rounded-lg bg-[#faf7f2]"><span className="font-semibold text-[#1e1b4b] block mb-1">Attack Surface</span><span className="text-[#6b7280]">{Math.round(finding.attack_surface_score * 100)}%</span></div>
          </div>
          {ai.technical_explanation && (
            <div className="mt-3 space-y-3">
              <div className="p-3 rounded-lg bg-[#ede9fe] border border-[#c4b5fd]">
                <div className="flex items-center gap-1.5 mb-1"><Sparkles className="w-3 h-3 text-[#7c3aed]" /><span className="font-semibold text-[#4c1d95] text-xs">AI Technical Analysis</span></div>
                <p className="text-xs text-[#4c1d95] leading-relaxed">{ai.technical_explanation}</p>
              </div>
              <div className="p-3 rounded-lg bg-[#fef3c7] border border-[#fcd34d]">
                <span className="font-semibold text-[#92400e] text-xs block mb-1">Business Impact</span>
                <p className="text-xs text-[#92400e] leading-relaxed">{ai.business_impact}</p>
              </div>
              <div className="p-3 rounded-lg bg-[#dcfce7] border border-[#86efac]">
                <span className="font-semibold text-[#166534] text-xs block mb-1">Remediation Guidance</span>
                <p className="text-xs text-[#166534] leading-relaxed">{ai.remediation_guidance}</p>
              </div>
            </div>
          )}
          {finding.compliance_mappings && finding.compliance_mappings.length > 0 && (
            <div className="mt-3"><span className="text-xs font-semibold text-[#1e1b4b] block mb-1.5">Compliance Violations</span>
              <div className="flex flex-wrap gap-1.5">{finding.compliance_mappings.map((m: any, i: number) => (
                <span key={i} className="px-2 py-1 rounded-md bg-[#fef2f2] border border-[#fecaca] text-[10px] font-medium text-[#dc2626]">{m.framework} {m.control}</span>
              ))}</div>
            </div>
          )}
        </motion.div>
      )}
    </motion.div>
  );
}

function AttackChainViz({ correlation }: { correlation: any }) {
  const chains = correlation?.attack_chains || [];
  if (chains.length === 0) return <div className="text-center text-[#6b7280] py-8 text-sm">No attack chains detected for this scan.</div>;
  return (
    <div className="space-y-6">
      {chains.map((chain: any) => (
        <div key={chain.chain_id} className="rounded-xl border border-[#fecaca] bg-gradient-to-r from-[#fef2f2] to-white p-5">
          <div className="flex items-center gap-2 mb-4">
            <div className="w-8 h-8 rounded-lg bg-[#dc2626] flex items-center justify-center"><GitBranch className="w-4 h-4 text-white" /></div>
            <div><div className="font-bold text-[#1e1b4b] text-sm">{chain.name}</div><div className="text-xs text-[#6b7280]">{chain.description}</div></div>
            <span className="ml-auto px-2 py-1 rounded-md bg-[#dc2626] text-white text-xs font-bold">{chain.escalated_severity}</span>
          </div>
          <div className="flex flex-col gap-1 ml-4">
            {chain.attack_path.map((step: any, i: number) => (
              <motion.div key={i} initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.15 }} className="flex items-start gap-3">
                <div className="flex flex-col items-center">
                  <div className={`w-6 h-6 rounded-full flex items-center justify-center text-white text-xs font-bold ${i === chain.attack_path.length - 1 ? "bg-[#dc2626]" : "bg-[#7c3aed]"}`}>{step.step}</div>
                  {i < chain.attack_path.length - 1 && <div className="w-0.5 h-6 bg-[#c4b5fd]" />}
                </div>
                <div className="pb-2"><div className="text-sm font-semibold text-[#1e1b4b]">{step.label}</div><div className="text-xs text-[#6b7280]">{step.detail}</div></div>
              </motion.div>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}

function ComplianceSection({ compliance }: { compliance: any }) {
  const fw = compliance?.framework_summary || {};
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {Object.entries(fw).map(([name, data]: [string, any]) => (
        <div key={name} className="rounded-xl border border-[#e5e0db] bg-white p-5">
          <div className="text-sm font-bold text-[#1e1b4b] mb-3">{name}</div>
          <div className="relative w-full h-3 rounded-full bg-[#f5f0eb] overflow-hidden mb-2">
            <motion.div initial={{ width: 0 }} animate={{ width: `${data.compliance_percentage}%` }} transition={{ duration: 1, ease: "easeOut" }}
              className="h-full rounded-full" style={{ backgroundColor: data.compliance_percentage >= 80 ? "#22c55e" : data.compliance_percentage >= 50 ? "#eab308" : "#dc2626" }} />
          </div>
          <div className="flex justify-between text-xs text-[#6b7280]">
            <span>{data.compliance_percentage}% compliant</span>
            <span>{data.failed} violations</span>
          </div>
        </div>
      ))}
    </div>
  );
}

export default function DashboardView({ data }: { data: any }) {
  const [activeTab, setActiveTab] = useState("overview");
  const posture = data.posture || {};
  const sevDist = posture.severity_distribution || {};
  const pieData = Object.entries(sevDist).filter(([, v]) => (v as number) > 0).map(([k, v]) => ({ name: k, value: v as number, color: SEVERITY_COLORS[k] }));
  const confDist = posture.confidence_distribution || [];
  const tabs = [
    { id: "overview", label: "Dashboard", icon: BarChart3 },
    { id: "findings", label: "Findings", icon: AlertTriangle },
    { id: "chains", label: "Attack Chains", icon: GitBranch },
    { id: "compliance", label: "Compliance", icon: FileCheck },
    { id: "timeline", label: "Posture", icon: TrendingUp },
  ];

  return (
    <div>
      {/* Header Stats */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-6">
        {[
          { label: "Findings", value: data.finding_count, color: "#7c3aed" },
          { label: "Critical", value: sevDist.CRITICAL || 0, color: "#dc2626" },
          { label: "High", value: sevDist.HIGH || 0, color: "#f97316" },
          { label: "Attack Chains", value: data.correlation?.chain_count || 0, color: "#4c1d95" },
          { label: "Risk %", value: posture.risk_score ?? 0, color: (posture.risk_score ?? 0) >= 50 ? "#dc2626" : (posture.risk_score ?? 0) >= 20 ? "#f97316" : "#22c55e" },
        ].map((s, i) => (
          <motion.div key={s.label} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }}
            className="rounded-xl border border-[#e5e0db] bg-white p-4 text-center hover:shadow-md transition-shadow">
            <div className="text-2xl font-bold" style={{ color: s.color }}><AnimatedCounter value={s.value} /></div>
            <div className="text-xs text-[#6b7280] mt-1">{s.label}</div>
          </motion.div>
        ))}
      </div>

      {/* Tab Nav */}
      <div className="flex gap-1 mb-6 p-1 rounded-xl bg-white border border-[#e5e0db] overflow-x-auto">
        {tabs.map((t) => (
          <button key={t.id} onClick={() => setActiveTab(t.id)}
            className={`flex items-center gap-2 px-4 py-2.5 rounded-lg text-sm font-medium transition-all whitespace-nowrap ${activeTab === t.id ? "bg-[#7c3aed] text-white shadow-md" : "text-[#6b7280] hover:bg-[#f5f0eb]"}`}>
            <t.icon className="w-4 h-4" />{t.label}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      {activeTab === "overview" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Infrastructure Risk Gauge */}
            <div className="rounded-xl border border-[#e5e0db] bg-white p-6 flex flex-col items-center justify-center">
              <PostureGauge score={posture.risk_score ?? 0} label={posture.risk_level || "Safe"} isRisk={true} />
            </div>
            {/* Severity Pie */}
            <div className="rounded-xl border border-[#e5e0db] bg-white p-6">
              <h3 className="text-sm font-semibold text-[#1e1b4b] mb-4">Severity Distribution</h3>
              {pieData.length > 0 ? (
                <ResponsiveContainer width="100%" height={180}>
                  <PieChart><Pie data={pieData} dataKey="value" cx="50%" cy="50%" innerRadius={40} outerRadius={70} paddingAngle={3}>
                    {pieData.map((d, i) => <Cell key={i} fill={d.color} />)}
                  </Pie><Tooltip /></PieChart>
                </ResponsiveContainer>
              ) : <div className="text-center text-[#6b7280] text-sm py-10">No findings</div>}
              <div className="flex flex-wrap justify-center gap-3 mt-2">
                {pieData.map((d) => (<div key={d.name} className="flex items-center gap-1.5"><div className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: d.color }} /><span className="text-xs text-[#6b7280]">{d.name}: {d.value}</span></div>))}
              </div>
            </div>
            {/* Confidence Dist */}
            <div className="rounded-xl border border-[#e5e0db] bg-white p-6">
              <h3 className="text-sm font-semibold text-[#1e1b4b] mb-4">Confidence Distribution</h3>
              <ResponsiveContainer width="100%" height={180}>
                <BarChart data={confDist}><XAxis dataKey="range" tick={{ fontSize: 9 }} /><YAxis allowDecimals={false} tick={{ fontSize: 10 }} /><Tooltip /><Bar dataKey="count" fill="#7c3aed" radius={[4, 4, 0, 0]} /></BarChart>
              </ResponsiveContainer>
            </div>
          </div>
          {/* AI Summary */}
          {data.ai_summary?.executive_summary && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }}
              className="rounded-xl border border-[#c4b5fd] bg-[#ede9fe] p-5">
              <div className="flex items-center gap-2 mb-2"><Sparkles className="w-4 h-4 text-[#7c3aed]" /><span className="text-sm font-bold text-[#4c1d95]">AI Executive Summary</span>
                <span className="ml-auto px-2 py-0.5 rounded text-[10px] font-medium bg-[#7c3aed] text-white">{data.ai_summary.ai_source}</span>
              </div>
              <p className="text-sm text-[#4c1d95] leading-relaxed">{data.ai_summary.executive_summary}</p>
            </motion.div>
          )}
          {/* Compliance Quick View */}
          <ComplianceSection compliance={data.compliance} />
        </div>
      )}

      {activeTab === "findings" && (
        <div className="space-y-3">
          <div className="text-sm text-[#6b7280] mb-2">{data.findings?.length || 0} findings from <span className="font-mono text-[#7c3aed]">{data.filename}</span></div>
          {(data.compliance?.mapped_findings || data.findings || []).map((f: any, i: number) => <FindingCard key={f.id || i} finding={f} index={i} />)}
        </div>
      )}

      {activeTab === "chains" && <AttackChainViz correlation={data.correlation} />}

      {activeTab === "compliance" && (
        <div className="space-y-6">
          <ComplianceSection compliance={data.compliance} />
          <div className="rounded-xl border border-[#e5e0db] bg-white p-5">
            <h3 className="text-sm font-semibold text-[#1e1b4b] mb-3">Compliance Violations Detail</h3>
            <div className="space-y-2">
              {(data.compliance?.violations || []).map((v: any, i: number) => (
                <div key={i} className="flex items-center gap-3 p-3 rounded-lg bg-[#faf7f2] text-xs">
                  <span className="px-2 py-1 rounded bg-[#dc2626] text-white font-bold">{v.framework}</span>
                  <span className="font-mono text-[#7c3aed]">{v.control}</span>
                  <span className="text-[#6b7280] flex-1">{v.control_description}</span>
                  <span className="font-medium text-[#1e1b4b]">{v.finding_title}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {activeTab === "timeline" && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="rounded-xl border border-[#fecaca] bg-gradient-to-br from-[#fef2f2] to-white p-6 flex flex-col items-center">
              <h3 className="text-sm font-semibold text-[#dc2626] mb-4">Current Infrastructure Risk</h3>
              <PostureGauge score={posture.risk_score ?? 0} label={posture.risk_level || "Safe"} isRisk={true} />
            </div>
            <div className="rounded-xl border border-[#86efac] bg-gradient-to-br from-[#dcfce7] to-white p-6 flex flex-col items-center">
              <h3 className="text-sm font-semibold text-[#166534] mb-4">After Remediation (Critical + High Fixed)</h3>
              <PostureGauge score={posture.posture_after ?? 100} label={posture.posture_after === 100 ? "Fully Safe" : "Residual Low Risk"} />
            </div>
          </div>
          <div className="rounded-xl border border-[#e5e0db] bg-white p-6">
            <h3 className="text-sm font-semibold text-[#1e1b4b] mb-4">Remediation Safety Trajectory</h3>
            <ResponsiveContainer width="100%" height={250}>
              <LineChart data={[
                { name: "Current", score: 100 - (posture.risk_score ?? 0) },
                { name: "Quick Wins", score: Math.min(100, 100 - (posture.risk_score ?? 0) + Math.round((posture.risk_score ?? 0) * 0.3)) },
                { name: "Critical Fixed", score: Math.min(100, 100 - (posture.risk_score ?? 0) + Math.round((posture.risk_score ?? 0) * 0.65)) },
                { name: "Full Remediation", score: posture.posture_after ?? 100 },
              ]}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e5e0db" /><XAxis dataKey="name" tick={{ fontSize: 11 }} /><YAxis domain={[0, 100]} tick={{ fontSize: 11 }} />
                <Tooltip /><Line type="monotone" dataKey="score" stroke="#22c55e" strokeWidth={3} dot={{ r: 5, fill: "#22c55e" }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}
    </div>
  );
}
