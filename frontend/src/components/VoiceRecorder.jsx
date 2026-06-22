import { useState, useRef, useCallback } from 'react'

export default function VoiceRecorder({ onTranscript, disabled }) {
  const [listening, setListening] = useState(false)
  const [supported] = useState(() => 'webkitSpeechRecognition' in window || 'SpeechRecognition' in window)
  const recognitionRef = useRef(null)

  const startListening = useCallback(() => {
    if (!supported) return

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    const recognition = new SpeechRecognition()
    recognitionRef.current = recognition

    recognition.continuous = false
    recognition.interimResults = false
    recognition.lang = 'en-US'

    recognition.onstart = () => setListening(true)

    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript
      onTranscript(transcript)
    }

    recognition.onerror = (event) => {
      console.error('Speech recognition error:', event.error)
      setListening(false)
    }

    recognition.onend = () => setListening(false)

    recognition.start()
  }, [supported, onTranscript])

  const stopListening = useCallback(() => {
    if (recognitionRef.current) {
      recognitionRef.current.stop()
    }
    setListening(false)
  }, [])

  if (!supported) {
    return (
      <div className="text-xs text-slate-500 px-2">
        Voice not supported — use Chrome
      </div>
    )
  }

  return (
    <button
      onClick={listening ? stopListening : startListening}
      disabled={disabled}
      title={listening ? 'Stop listening' : 'Click to speak'}
      className={`
        flex items-center justify-center w-10 h-10 rounded-full transition-all duration-200
        ${listening
          ? 'bg-red-500 hover:bg-red-600 shadow-lg shadow-red-500/40'
          : 'bg-slate-600 hover:bg-slate-500'
        }
        ${disabled ? 'opacity-40 cursor-not-allowed' : 'cursor-pointer'}
      `}
    >
      {listening ? (
        /* Animated mic icon when listening */
        <span className="flex gap-0.5 items-end h-4">
          {[0, 1, 2].map(i => (
            <span
              key={i}
              className="w-0.5 bg-white rounded-full pulse-dot"
              style={{
                height: `${[60, 100, 70][i]}%`,
                animationDelay: `${i * 0.2}s`
              }}
            />
          ))}
        </span>
      ) : (
        /* Mic icon */
        <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 24 24">
          <path d="M12 1a4 4 0 0 1 4 4v6a4 4 0 0 1-8 0V5a4 4 0 0 1 4-4zm0 2a2 2 0 0 0-2 2v6a2 2 0 0 0 4 0V5a2 2 0 0 0-2-2zm7 8a7 7 0 0 1-14 0H3a9 9 0 0 0 8 8.94V22h2v-2.06A9 9 0 0 0 21 11h-2z"/>
        </svg>
      )}
    </button>
  )
}
