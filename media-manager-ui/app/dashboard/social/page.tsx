'use client';

import { useEffect, useState } from 'react';
import { API_URL } from '@/lib/config';
import { useSearchParams, useRouter } from 'next/navigation';

interface SocialAccount {
  id: number;
  platform: string;
  name: string;
  connected_at: string;
}

export default function SocialMediaPage() {
  const [accounts, setAccounts] = useState<SocialAccount[]>([]);
  const [loading, setLoading] = useState(false);
  const searchParams = useSearchParams();
  const router = useRouter();

  useEffect(() => {
    const error = searchParams.get('error');
    const success = searchParams.get('success');

    if (error) {
        alert(`Error connecting account: ${error}`);
        router.replace('/dashboard/social');
    }
    if (success) {
        alert('Account connected successfully!');
        router.replace('/dashboard/social');
    }

    fetchAccounts();
  }, [searchParams, router]);

  const fetchAccounts = async () => {
    const token = localStorage.getItem('token');
    if (!token) {
        router.push('/login');
        return;
    }
    try {
      const res = await fetch(`${API_URL}/social/`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (res.status === 401) {
          localStorage.removeItem('token');
          router.push('/login');
          return;
      }

      if (res.ok) {
        const data = await res.json();
        setAccounts(data);
      }
    } catch (err) {
      console.error(err);
    }
  };

  const handleConnect = async (platform: string) => {
    setLoading(true);
    const token = localStorage.getItem('token');
    if (!token) {
        router.push('/login');
        return;
    }
    try {
      const res = await fetch(`${API_URL}/social/connect/${platform}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      
      if (res.status === 401) {
          localStorage.removeItem('token');
          router.push('/login');
          return;
      }

      if (res.ok) {
        const data = await res.json();
        window.location.href = data.auth_url;
      } else {
          alert('Failed to initiate connection');
      }
    } catch (err) {
      console.error(err);
    } finally {
        setLoading(false);
    }
  };

  const isConnected = (platform: string) => {
      return accounts.some(acc => acc.platform === platform);
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-4 text-black">Social Media Accounts</h1>
      <div className="bg-white p-6 rounded shadow">
        <p className="text-gray-600 mb-4">Connect and manage your social media profiles.</p>
        <div className="space-y-4">
            {['twitter', 'linkedin', 'instagram', 'facebook', 'youtube'].map((platform) => (
                <div key={platform} className="flex items-center justify-between p-4 border rounded">
                    <span className="font-semibold text-black capitalize">{platform}</span>
                    {isConnected(platform) ? (
                        <span className="text-green-600 font-bold">Connected</span>
                    ) : (
                        <button 
                            onClick={() => handleConnect(platform)}
                            disabled={loading}
                            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-blue-300 capitalize"
                        >
                            Connect {platform}
                        </button>
                    )}
                </div>
            ))}
        </div>
      </div>
    </div>
  );
}

