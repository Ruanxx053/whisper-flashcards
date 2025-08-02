"use client";
import React, { useState, useRef } from "react";

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [videoUrl, setVideoUrl] = useState<string>("");
  const [taskId, setTaskId] = useState<string | null>(null);
  const [status, setStatus] = useState<string>("");
  const [downloadUrl, setDownloadUrl] = useState<string>("");
  const [error, setError] = useState<string>("");
  const pollingRef = useRef<number | null>(null);
  const [prompt, setPrompt] = useState("请根据以下内容，提炼出视频的主要要点，输出为一个简明扼要的中文总结：\n\n{text}");
  const [summary, setSummary] = useState<string>("");

  const onFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setFile(e.target.files?.[0] || null);
    setVideoUrl(""); // 互斥
    setStatus("");
    setDownloadUrl("");
    setError("");
  };

  const onUrlChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setVideoUrl(e.target.value);
    setFile(null); // 互斥
    setStatus("");
    setDownloadUrl("");
    setError("");
  };

  const pollStatus = (taskId: string) => {
    pollingRef.current = window.setInterval(async () => {
      const res = await fetch(`http://localhost:8000/status/${taskId}`);
      const data = await res.json();
      if (data.status === "done") {
        setStatus("已完成！");
        setDownloadUrl(`http://localhost:8000/download/${taskId}`);
        if (pollingRef.current) clearInterval(pollingRef.current);
      } else if (data.status === "error") {
        setError(data.error || "生成失败");
        setStatus("");
        if (pollingRef.current) clearInterval(pollingRef.current);
      } else {
        setStatus("处理中...");
      }
    }, 2000);
  };

  const onSubmit = async () => {
    setStatus("");
    setError("");
    setSummary("");
    let res, data;
    if (file) {
      setStatus("上传中...");
      const formData = new FormData();
      formData.append("file", file);
      formData.append("prompt", prompt);
      res = await fetch("http://localhost:8000/submit/", {
        method: "POST",
        body: formData,
      });
      data = await res.json();
    } else if (videoUrl) {
      setStatus("解析视频链接中...");
      res = await fetch("http://localhost:8000/submit_url/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: videoUrl, prompt }),
      });
      data = await res.json();
    } else {
      setError("请上传音频或输入视频链接");
      return;
    }
    if (data.summary) {
      setSummary(data.summary);
      setStatus("已完成！");
    } else {
      setError("生成失败");
    }
  };

  return (
    <div style={{ maxWidth: 480, margin: "50px auto", fontFamily: 'sans-serif' }}>
      <div style={{ background: '#fff', borderRadius: 12, boxShadow: '0 2px 16px #0001', padding: 32 }}>
        <h1 style={{ textAlign: 'center', color: '#0070f3', marginBottom: 24 }}>Whisper-Flashcards</h1>
        <div style={{ marginBottom: 16 }}>
          <label style={{ fontWeight: 500 }}>上传音频 (.wav)：</label>
          <input type="file" accept=".wav" onChange={onFileChange} disabled={!!videoUrl} style={{ marginLeft: 8 }} />
        </div>
        <div style={{ marginBottom: 16 }}>
          <label style={{ fontWeight: 500 }}>或输入视频链接：</label>
          <input
            type="text"
            value={videoUrl}
            onChange={onUrlChange}
            placeholder="YouTube/Bilibili 链接"
            style={{ width: '70%', padding: 6, marginLeft: 8 }}
            disabled={!!file}
          />
        </div>
        <div style={{ marginBottom: 16 }}>
          <label style={{ fontWeight: 500 }}>自定义提示词：</label>
          <textarea
            value={prompt}
            onChange={e => setPrompt(e.target.value)}
            rows={4}
            style={{ width: "100%", marginBottom: 12 }}
          />
        </div>
        <button
          onClick={onSubmit}
          style={{
            width: '100%',
            padding: '12px 0',
            background: '#0070f3',
            color: '#fff',
            border: 'none',
            borderRadius: 6,
            fontSize: 18,
            fontWeight: 600,
            cursor: (file || videoUrl) && !downloadUrl ? 'pointer' : 'not-allowed',
            opacity: (file || videoUrl) && !downloadUrl ? 1 : 0.5,
            marginTop: 8,
          }}
          disabled={!(file || videoUrl) || !!downloadUrl}
        >
          生成总结文本
        </button>
        {summary && (
          <div style={{ marginTop: 24, background: "#f7f7f7", padding: 16, borderRadius: 8 }}>
            <h3>总结结果：</h3>
            <pre style={{ whiteSpace: "pre-wrap" }}>{summary}</pre>
          </div>
        )}
        <div style={{ marginTop: 24, textAlign: 'center' }}>
          {status && <div style={{ color: '#333', fontWeight: 500 }}>{status}</div>}
          {error && <div style={{ color: '#c00', fontWeight: 500 }}>{error}</div>}
          {downloadUrl && (
            <a
              href={downloadUrl}
              download
              style={{
                display: 'inline-block',
                marginTop: 16,
                color: '#fff',
                background: '#28a745',
                padding: '10px 28px',
                borderRadius: 6,
                fontWeight: 600,
                fontSize: 18,
                textDecoration: 'none',
              }}
            >
              下载卡片包
            </a>
          )}
        </div>
      </div>
    </div>
  );
} 