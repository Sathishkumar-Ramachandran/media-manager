import StatsCard from '@/components/dashboard/StatsCard';

export default function DashboardPage() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4 text-black">Welcome to Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <StatsCard title="Recent Activity">
          <p>No recent activity.</p>
        </StatsCard>
        <StatsCard title="Content Stats">
          <p>0 Posts published.</p>
        </StatsCard>
        <StatsCard title="Upcoming">
          <p>No upcoming events.</p>
        </StatsCard>
      </div>
    </div>
  );
}
