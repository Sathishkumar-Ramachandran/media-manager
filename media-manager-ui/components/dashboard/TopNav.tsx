'use client';

import { usePathname } from 'next/navigation';

const navItems = [
  { name: 'Dashboard', href: '/dashboard' },
  { name: 'Content Studio', href: '/dashboard/studio' },
  { name: 'Content Calendar', href: '/dashboard/calendar' },
  { name: 'Analytics', href: '/dashboard/analytics' },
  { name: 'Social Media', href: '/dashboard/social' },
  { name: 'Admin', href: '/dashboard/admin' },
];

export default function TopNav() {
  const pathname = usePathname();
  
  return (
    <header className="bg-white shadow p-4 flex justify-between items-center">
      <h2 className="text-xl font-semibold text-gray-800">
        {navItems.find(i => i.href === pathname)?.name || 'Dashboard'}
      </h2>
      <div className="flex items-center space-x-4">
        <div className="w-8 h-8 bg-gray-300 rounded-full"></div>
        <span className="text-gray-600">User</span>
      </div>
    </header>
  );
}
