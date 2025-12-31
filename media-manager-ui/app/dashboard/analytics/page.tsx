export default function AnalyticsPage() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4 text-black">Analytics</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-white p-6 rounded shadow">
            <h3 className="text-lg font-semibold mb-2 text-black">Engagement Overview</h3>
            <div className="h-40 bg-gray-100 flex items-center justify-center text-gray-400">Chart Placeholder</div>
        </div>
        <div className="bg-white p-6 rounded shadow">
            <h3 className="text-lg font-semibold mb-2 text-black">Audience Growth</h3>
            <div className="h-40 bg-gray-100 flex items-center justify-center text-gray-400">Chart Placeholder</div>
        </div>
      </div>
    </div>
  );
}
