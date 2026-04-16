import { useState } from 'react'
import axios from 'axios'
import AnalysisReport from './components/AnalysisReport'
import './App.css'

function App() {
  const [inputMode, setInputMode] = useState('url') // 'url' | 'question'
  const [platform, setPlatform] = useState('polymarket')
  const [url, setUrl] = useState('')
  const [question, setQuestion] = useState('')
  const [resolutionCriteria, setResolutionCriteria] = useState('')
  const [userPrice, setUserPrice] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  
  const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'
  
  const handleAnalyze = async () => {
    setLoading(true)
    setError('')
    setResult(null)
    
    try {
      let response
      if (inputMode === 'url') {
        if (!url.trim()) {
          throw new Error('请输入预测市场 URL')
        }
        response = await axios.post(`${API_BASE_URL}/analyze/url`, {
          url: url.trim(),
          platform: platform,
        })
      } else {
        if (!question.trim()) {
          throw new Error('请输入问题')
        }
        response = await axios.post(`${API_BASE_URL}/analyze/question`, {
          question: question.trim(),
          resolution_criteria: resolutionCriteria.trim(),
          user_provided_price: userPrice ? parseFloat(userPrice) : null,
        })
      }
      
      setResult(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || err.message || '分析失败，请重试')
    } finally {
      setLoading(false)
    }
  }
  
  const getRecommendationColor = (rec) => {
    if (rec === 'buy') return 'bg-green-100 text-green-800 border-green-300'
    if (rec === 'avoid') return 'bg-red-100 text-red-800 border-red-300'
    return 'bg-gray-100 text-gray-800 border-gray-300'
  }
  
  const getRecommendationText = (rec) => {
    if (rec === 'buy') return '✅ 推荐买入 (Positive EV)'
    if (rec === 'avoid') return '⚠️ 不推荐买入 (Negative EV)'
    return '➖ EV 接近零，观望'
  }
  
  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 py-6 sm:px-6 lg:px-8">
          <h1 className="text-3xl font-bold text-gray-900">
            预测市场小白助手
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            AI 驱动的期望值（EV）分析助手，帮你做出理性决策
          </p>
        </div>
      </header>
      
      <main className="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        {/* Input Form */}
        <div className="bg-white rounded-lg shadow p-6 mb-8">
          {/* Input Mode Switch */}
          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              输入方式
            </label>
            <div className="flex gap-4">
              <label className="inline-flex items-center">
                <input
                  type="radio"
                  value="url"
                  checked={inputMode === 'url'}
                  onChange={() => setInputMode('url')}
                  className="text-blue-600"
                />
                <span className="ml-2 text-gray-700">预测市场 URL</span>
              </label>
              <label className="inline-flex items-center">
                <input
                  type="radio"
                  value="question"
                  checked={inputMode === 'question'}
                  onChange={() => setInputMode('question')}
                  className="text-blue-600"
                />
                <span className="ml-2 text-gray-700">自定义问题</span>
              </label>
            </div>
          </div>
          
          {/* Platform Selection (for URL mode) */}
          {inputMode === 'url' && (
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                平台
              </label>
              <div className="flex gap-4">
                <label className="inline-flex items-center">
                  <input
                    type="radio"
                    value="polymarket"
                    checked={platform === 'polymarket'}
                    onChange={() => setPlatform('polymarket')}
                    className="text-blue-600"
                  />
                  <span className="ml-2 text-gray-700">Polymarket</span>
                </label>
                <label className="inline-flex items-center">
                  <input
                    type="radio"
                    value="kalshi"
                    checked={platform === 'kalshi'}
                    onChange={() => setPlatform('kalshi')}
                    className="text-blue-600"
                  />
                  <span className="ml-2 text-gray-700">Kalshi</span>
                </label>
              </div>
            </div>
          )}
          
          {/* URL Input */}
          {inputMode === 'url' && (
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                市场 URL
              </label>
              <input
                type="text"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                placeholder="https://polymarket.com/market/..."
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
          )}
          
          {/* Question Input */}
          {inputMode === 'question' && (
            <>
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  问题
                </label>
                <input
                  type="text"
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="Will ... happen in 2026?"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                />
              </div>
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  判定标准 (可选)
                </label>
                <textarea
                  value={resolutionCriteria}
                  onChange={(e) => setResolutionCriteria(e.target.value)}
                  placeholder="描述如何判定结果..."
                  rows={3}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                />
              </div>
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  当前市场价格 (0-1，可选)
                </label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  max="1"
                  value={userPrice}
                  onChange={(e) => setUserPrice(e.target.value)}
                  placeholder="0.50"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500"
                />
                <p className="mt-1 text-xs text-gray-500">
                  如果提供，将用于计算期望值 EV
                </p>
              </div>
            </>
          )}
          
          {/* Analyze Button */}
          <div>
            <button
              onClick={handleAnalyze}
              disabled={loading}
              className="w-full bg-blue-600 disabled:bg-gray-400 text-white py-2 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 transition-colors"
            >
              {loading ? '分析中...' : '开始分析'}
            </button>
          </div>
          
          {/* Error Message */}
          {error && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-md text-red-700">
              {error}
            </div>
          )}
        </div>
        
        {/* Analysis Result */}
        {result && <AnalysisReport result={result} />}
      </main>
    </div>
  )
}

export default App
