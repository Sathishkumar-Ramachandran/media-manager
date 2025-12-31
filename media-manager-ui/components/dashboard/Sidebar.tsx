'use client';

import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';

const navItems = [
  { name: 'Dashboard', href: '/dashboard' },
  { name: 'All Contents', href: '/dashboard/content' },
  { name: 'Content Studio', href: '/dashboard/studio' },
  { name: 'Content Calendar', href: '/dashboard/calendar' },
  { name: 'Analytics', href: '/dashboard/analytics' },
  { name: 'Social Media', href: '/dashboard/social' },
  { name: 'Admin', href: '/dashboard/admin' },
];

export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();

  return (
    <aside className="w-64 bg-gray-900 text-white flex flex-col">
      <div className="p-4 text-xl font-bold border-b border-gray-800">
        Media Manager
      </div>
      <nav className="flex-1 p-4 space-y-2">
        {navItems.map((item) => (
          <Link
            key={item.name}
            href={item.href}
            className={`block p-2 rounded ${
              pathname === item.href ? 'bg-gray-800 text-blue-400' : 'hover:bg-gray-800'
            }`}
          >
            {item.name}
          </Link>
        ))}
      </nav>
      <div className="p-4 border-t border-gray-800">
          <button onClick={() => {
              localStorage.removeItem('token');
              router.push('/login');
          }} className="text-red-400 hover:text-red-300">Logout</button>
      </div>
    </aside>
  );
}
