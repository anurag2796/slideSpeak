import React, { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Link, useParams, useNavigate } from 'react-router-dom';
import { PlusCircle, Upload, FileText, Monitor, Download, ArrowRight, Loader } from 'lucide-react';

const API_URL = "http://localhost:8000";

function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen bg-gray-50 text-gray-900 font-sans">
        <header className="bg-white border-b border-gray-200 sticky top-0 z-10">
          <div className="max-w-5xl mx-auto px-6 h-16 flex items-center justify-between">
            <Link to="/" className="text-xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
              SlideSpeak
            </Link>
          </div>
        </header>
        <main className="max-w-5xl mx-auto px-6 py-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/session/:id" element={<SessionView />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

function Dashboard() {
  const [sessions, setSessions] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetch(`${API_URL}/sessions`)
      .then(res => res.json())
      .then(data => {
        setSessions(data);
        setLoading(false);
      })
      .catch(err => setLoading(false));
  }, []);

  const createSession = async () => {
    const name = prompt("Enter session name (e.g., 'Bio 101 - Lecture 3'):");
    if (!name) return;

    const res = await fetch(`${API_URL}/sessions`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name })
    });
    const data = await res.json();
    navigate(`/session/${data.session_id}`);
  };

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-2xl font-semibold text-gray-800">Your Sessions</h1>
        <button onClick={createSession} className="flex items-center gap-2 bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 transition shadow-sm">
          <PlusCircle size={20} />
          New Session
        </button>
      </div>

      {loading ? (
        <div className="flex justify-center py-20"><Loader className="animate-spin text-blue-500" /></div>
      ) : sessions.length === 0 ? (
        <div className="text-center py-20 bg-white rounded-xl border border-dashed border-gray-300">
          <p className="text-gray-500 mb-4">No sessions found.</p>
          <button onClick={createSession} className="text-blue-600 hover:underline">Create your first session</button>
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {sessions.map(sid => (
            <Link key={sid} to={`/session/${sid}`} className="block group">
              <div className="bg-white p-6 rounded-xl border border-gray-200 hover:border-blue-400 hover:shadow-md transition">
                <h3 className="font-medium text-gray-800 mb-2 truncate">{sid}</h3>
                <div className="text-sm text-gray-500 flex items-center gap-1 group-hover:text-blue-600">
                  View Session <ArrowRight size={14} />
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}

function SessionView() {
  const { id } = useParams();
  const [files, setFiles] = useState([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [resultFiles, setResultFiles] = useState([]);
  const fileInputRef = React.useRef(null);

  // Mock refreshing state or just relying on user actions

  const handleUpload = async (e, type) => {
    const selectedFiles = e.target.files;
    if (!selectedFiles.length) return;

    const formData = new FormData();
    formData.append('file', selectedFiles[0]); // Handle one for now

    try {
      const res = await fetch(`${API_URL}/sessions/${id}/upload?type=${type}`, {
        method: 'POST',
        body: formData
      });
      if (res.ok) {
        const data = await res.json();
        setFiles(prev => [...prev, { name: data.filename, type }]);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const processSession = async () => {
    setIsProcessing(true);
    try {
      const res = await fetch(`${API_URL}/sessions/${id}/process`, {
        method: 'POST'
      });
      const data = await res.json();
      if (data.output_files) {
        setResultFiles(data.output_files);
        // data.output_files is list of absolute paths, backend returns full path
        // We need to serve them.
      }
    } catch (err) {
      alert("Processing failed");
    }
    setIsProcessing(false);
  };

  const getDownloadLink = (fullPath) => {
    const filename = fullPath.split('/').pop();
    return `${API_URL}/sessions/${id}/download/${filename}`;
  };

  return (
    <div>
      <div className="mb-6">
        <Link to="/" className="text-sm text-gray-500 hover:text-gray-800">&larr; Back to Dashboard</Link>
      </div>

      <h1 className="text-2xl font-bold mb-6">Session Workspace</h1>

      <div className="grid md:grid-cols-2 gap-8 mb-8">
        <div className="bg-white p-6 rounded-xl border border-gray-200">
          <h2 className="font-semibold flex items-center gap-2 mb-4">
            <Monitor className="text-purple-500" /> Slides (PDF)
          </h2>
          <label className="block border-2 border-dashed border-gray-200 rounded-lg p-8 text-center cursor-pointer hover:bg-gray-50 transition">
            <input type="file" accept=".pdf" className="hidden" onChange={(e) => handleUpload(e, 'pdf')} />
            <Upload className="mx-auto text-gray-400 mb-2" />
            <span className="text-sm text-gray-600">Drop PDF or click to browse</span>
          </label>
          <ul className="mt-4 space-y-2">
            {files.filter(f => f.type === 'pdf').map((f, i) => (
              <li key={i} className="text-sm flex items-center gap-2 text-gray-700 bg-gray-50 p-2 rounded">
                <FileText size={16} /> {f.name}
              </li>
            ))}
          </ul>
        </div>

        <div className="bg-white p-6 rounded-xl border border-gray-200">
          <h2 className="font-semibold flex items-center gap-2 mb-4">
            <FileText className="text-green-500" /> Transcripts (VTT)
          </h2>
          <label className="block border-2 border-dashed border-gray-200 rounded-lg p-8 text-center cursor-pointer hover:bg-gray-50 transition">
            <input type="file" accept=".vtt,.txt" className="hidden" onChange={(e) => handleUpload(e, 'transcript')} />
            <Upload className="mx-auto text-gray-400 mb-2" />
            <span className="text-sm text-gray-600">Drop VTT/TXT or click to browse</span>
          </label>
          <ul className="mt-4 space-y-2">
            {files.filter(f => f.type === 'transcript').map((f, i) => (
              <li key={i} className="text-sm flex items-center gap-2 text-gray-700 bg-gray-50 p-2 rounded">
                <FileText size={16} /> {f.name}
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="flex justify-center mb-12">
        <button
          onClick={processSession}
          disabled={isProcessing || files.length < 2}
          className={`px-8 py-3 rounded-xl font-medium text-lg flex items-center gap-2 shadow-lg transition
                    ${isProcessing || files.length < 2 ? 'bg-gray-300 text-gray-500 cursor-not-allowed' : 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white hover:scale-105'}
                `}
        >
          {isProcessing ? <Loader className="animate-spin" /> : <Monitor />}
          {isProcessing ? 'Processing Alignment...' : 'Process Session'}
        </button>
      </div>

      {resultFiles.length > 0 && (
        <div className="bg-green-50 border border-green-200 rounded-xl p-6">
          <h3 className="font-bold text-green-900 mb-4 flex items-center gap-2"><Download size={20} /> Results Ready</h3>
          <div className="space-y-2">
            {resultFiles.map((path, i) => (
              <div key={i} className="flex justify-between items-center bg-white p-3 rounded border border-green-100">
                <span className="text-sm font-medium text-gray-700">{path.split('/').pop()}</span>
                <a
                  href={getDownloadLink(path)}
                  target="_blank"
                  className="text-sm bg-green-600 text-white px-3 py-1.5 rounded hover:bg-green-700 flex items-center gap-1"
                >
                  <Download size={14} /> Download
                </a>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
