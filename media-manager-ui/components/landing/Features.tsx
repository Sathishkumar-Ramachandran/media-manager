export default function Features() {
  const features = [
    {
      title: 'Content Studio',
      description: 'Create and edit your content with our powerful tools.',
      icon: '🎨',
    },
    {
      title: 'Smart Scheduling',
      description: 'Schedule your posts for optimal engagement times.',
      icon: '📅',
    },
    {
      title: 'Deep Analytics',
      description: 'Understand your audience with detailed insights.',
      icon: '📊',
    },
  ];

  return (
    <div className="py-20 bg-gray-100">
      <div className="container mx-auto px-6">
        <h2 className="text-3xl font-bold text-center mb-12 text-gray-800">Why Choose Us?</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {features.map((feature, index) => (
            <div key={index} className="bg-white p-8 rounded-lg shadow-md text-center">
              <div className="text-4xl mb-4">{feature.icon}</div>
              <h3 className="text-xl font-bold mb-2 text-gray-800">{feature.title}</h3>
              <p className="text-gray-600">{feature.description}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
