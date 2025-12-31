interface StatsCardProps {
  title: string;
  children: React.ReactNode;
}

export default function StatsCard({ title, children }: StatsCardProps) {
  return (
    <div className="bg-white p-6 rounded shadow">
      <h3 className="text-lg font-semibold mb-2 text-black">{title}</h3>
      <div className="text-gray-600">{children}</div>
    </div>
  );
}
