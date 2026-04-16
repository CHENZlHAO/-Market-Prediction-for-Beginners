import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

function AnalysisReport({ result }) {
  const {
    market_data,
    news,
    ai_probability,
    ev_result,
    recommendation,
    ai_full_response,
  } = result

  const chartData = [
    {
      name: '市场隐含概率',
      probability: (market_data.implied_probability * 100).toFixed(1),
    },
    {
      name: 'AI 估算概率',
      probability: (ai_probability * 100).toFixed(1),
    },
  ]

  const getEvColor = () => {
    if (!ev_result) return 'text-gray-600'
    return ev_result.ev > 0 ? 'text-green-600' : 'text-red-600'
  }

  const getRecommendationBadge = () => {
    if (recommendation === 'buy') {
      return (
        <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-green-100 text-green-800">
          ✅ 推荐买入
        </span>
      )
    }
    if (recommendation === 'avoid') {
      return (
        <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-red-100 text-red-800">
          ⚠️ 不推荐买入
        </span>
      )
    }
    return (
      <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-gray-100 text-gray-800">
        ➖ 保持观望
      </span>
    )
  }

  return (
    <div className="space-y-6">
      {/* Market Info */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">市场信息</h2>
        <div className="space-y-3">
          <div>
            <h3 className="text-lg font-medium text-gray-800">
              {market_data.question}
            </h3>
          </div>
          {market_data.resolution_criteria && (
            <div>
              <p className="text-sm font-medium text-gray-700">判定标准：</p>
              <p className="text-sm text-gray-600 mt-1">
                {market_data.resolution_criteria}
              </p>
            </div>
          )}
          <div className="grid grid-cols-2 gap-4 mt-4">
            <div className="bg-gray-50 p-3 rounded">
              <p className="text-xs text-gray-500">平台</p>
              <p className="font-medium text-gray-900 capitalize">
                {market_data.platform}
              </p>
            </div>
            <div className="bg-gray-50 p-3 rounded">
              <p className="text-xs text-gray-500">当前卖价</p>
              <p className="font-medium text-gray-900">
                {(market_data.current_ask_price * 100).toFixed(1)}%
              </p>
            </div>
            <div className="bg-gray-50 p-3 rounded">
              <p className="text-xs text-gray-500">隐含概率</p>
              <p className="font-medium text-gray-900">
                {(market_data.implied_probability * 100).toFixed(1)}%
              </p>
            </div>
            <div className="bg-gray-50 p-3 rounded">
              <p className="text-xs text-gray-500">成交量</p>
              <p className="font-medium text-gray-900">
                ${(market_data.volume / 1000000).toFixed(2)}M
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Probability Comparison */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">概率对比</h2>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis domain={[0, 100]} unit="%" />
              <Tooltip formatter={(value) => [`${value}%`, '概率']} />
              <Bar dataKey="probability" fill="#3b82f6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div className="mt-4 p-4 bg-blue-50 rounded-md">
          <div className="flex justify-between items-center">
            <span className="text-sm font-medium text-blue-800">AI 估算概率</span>
            <span className="text-lg font-bold text-blue-900">
              {(ai_probability * 100).toFixed(1)}%
            </span>
          </div>
          <div className="flex justify-between items-center mt-2">
            <span className="text-sm font-medium text-blue-800">市场隐含概率</span>
            <span className="text-lg font-bold text-blue-900">
              {(market_data.implied_probability * 100).toFixed(1)}%
            </span>
          </div>
          <div className="flex justify-between items-center mt-2">
            <span className="text-sm font-medium text-blue-800">概率差</span>
            <span className={`text-lg font-bold ${getEvColor()}`}>
              {((ai_probability - market_data.implied_probability) * 100).toFixed(1)} pp
            </span>
          </div>
        </div>
      </div>

      {/* EV Result */}
      {ev_result && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">期望值 (EV) 计算</h2>
          <div className="grid grid-cols-3 gap-4 mb-4">
            <div className="p-4 rounded bg-gray-50">
              <p className="text-xs text-gray-500">期望收益 EV</p>
              <p className={`text-2xl font-bold ${getEvColor()}`}>
                {ev_result.ev.toFixed(4)}
              </p>
              <p className="text-xs text-gray-500 mt-1">per 1 unit contract</p>
            </div>
            <div className="p-4 rounded bg-gray-50">
              <p className="text-xs text-gray-500">扣除费用后 EV</p>
              <p className={`text-2xl font-bold ${getEvColor()}`}>
                {ev_result.ev_after_fees.toFixed(4)}
              </p>
            </div>
            <div className="p-4 rounded bg-gray-50">
              <p className="text-xs text-gray-500">利润率</p>
              <p className={`text-2xl font-bold ${getEvColor()}`}>
                {ev_result.ev_percent.toFixed(1)}%
              </p>
            </div>
          </div>
          <div className="flex items-center justify-between p-4 border rounded-md">
            <span className="font-medium text-gray-900">投资建议</span>
            {getRecommendationBadge()}
          </div>
          <div className="mt-4 text-sm text-gray-600">
            <p><strong>公式：</strong> EV = (P_real × Max_Profit) - ((1 - P_real) × Max_Loss)</p>
            <p className="mt-1">
              对于 1 美元二元合约简化为：EV = P_real - Current_Ask_Price（扣除费用后调整）
            </p>
            <p className="mt-1">
              <strong>结论：</strong> {ev_result.ev_after_fees > 0
                ? '正期望收益，建议买入。长期来看所有正 EV 交易累加会获利。'
                : '负期望收益，不建议买入。等待更好的价格或其他机会。'}
            </p>
          </div>
        </div>
      )}

      {/* Recent News */}
      {news && news.length > 0 && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            最近相关新闻 ({news.length})
          </h2>
          <div className="space-y-4">
            {news.map((article, idx) => (
              <div key={idx} className="border-b last:border-0 pb-4 last:pb-0">
                <a
                  href={article.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="hover:text-blue-600"
                >
                  <h3 className="font-medium text-gray-900">
                    {article.title}
                  </h3>
                </a>
                {article.description && (
                  <p className="text-sm text-gray-600 mt-1 line-clamp-2">
                    {article.description}
                  </p>
                )}
                <div className="mt-2 flex items-center gap-2 text-xs text-gray-500">
                  <span className="font-medium">{article.source}</span>
                  <span>•</span>
                  <span>{article.published_at.slice(0, 10)}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Full AI Response */}
      {ai_full_response && (
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            AI 完整分析
          </h2>
          <div className="bg-gray-50 p-4 rounded-md whitespace-pre-wrap text-sm text-gray-700">
            {ai_full_response}
          </div>
        </div>
      )}
    </div>
  )
}

export default AnalysisReport
