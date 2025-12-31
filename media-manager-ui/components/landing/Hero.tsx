import Link from 'next/link';

export default function Hero() {
  return (
    <div className="bg-gray-900 text-white py-20">
      <div className="container mx-auto px-6 text-center">
        <h1 className="text-5xl font-bold mb-4">Manage Your Media Like a Pro</h1>
        <p className="text-xl mb-8 text-gray-300">
          Streamline your content creation, scheduling, and analytics in one place.
        </p>
        <div className="space-x-4">
          <Link href="/signup" className="bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 px-6 rounded-lg transition">
            Get Started
          </Link>
          <Link href="/login" className="bg-transparent border border-white hover:bg-white hover:text-gray-900 text-white font-bold py-3 px-6 rounded-lg transition">
            Login
          </Link>
        </div>
      </div>
    </div>
  );
}
