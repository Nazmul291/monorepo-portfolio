'use client';

export default function AnalyticsPage() {
  return (
    <div className="min-h-screen p-6">
      <div className="mb-8">
        <h1 className="text-4xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-orange-600 to-red-600">
          Advanced Analytics
        </h1>
        <p className="mt-2 text-gray-600">Deep dive into your data with advanced analytics</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {['Predictive Analytics', 'Trend Analysis', 'Correlation Matrix', 'Regression Analysis', 'Time Series', 'Clustering'].map((feature) => (
          <div key={feature} className="bg-white shadow-lg rounded-xl p-6 border border-orange-100 hover:shadow-xl transition-shadow">
            <h3 className="text-lg font-semibold text-gray-800 mb-2">{feature}</h3>
            <p className="text-sm text-gray-500">Coming soon</p>
          </div>
        ))}
      </div>
    </div>
  );
}