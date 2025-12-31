'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { API_URL } from '@/lib/config';
import { 
  Plus, 
  FileText, 
  Calendar, 
  CheckCircle, 
  Clock, 
  MoreHorizontal, 
  Search, 
  Filter, 
  ArrowUpRight,
  LayoutGrid,
  List as ListIcon,
  Loader2
} from 'lucide-react';

interface Content {
  id: number;
  title: string;
  status: 'draft' | 'scheduled' | 'published';
  scheduled_at: string | null;
  created_at: string;
  media_url?: string;
  body?: string;
}

export default function ContentListPage() {
  const [contents, setContents] = useState<Content[]>([]);
  const [loading, setLoading] = useState(true);
  const [viewMode, setViewMode] = useState<'list' | 'grid'>('list');
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('all');
  const router = useRouter();

  useEffect(() => {
    fetchContents();
  }, []);

  const fetchContents = async () => {
    try {
      const token = localStorage.getItem('token');
      console.log("Fetching content with token:", token ? `${token.substring(0, 10)}...` : "null");
      
      if (!token) {
        console.log("No token found, redirecting to login");
        router.push('/login');
        return;
      }

      const res = await fetch(`${API_URL}/content/`, {
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        }
      });

      if (res.status === 401) {
        console.log("401 Unauthorized received from backend");
        localStorage.removeItem('token');
        router.push('/login');
        return;
      }

      if (!res.ok) throw new Error('Failed to fetch content');
      const data = await res.json();
      setContents(data);
    } catch (err: any) {
      console.error("Fetch error:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = () => {
    router.push('/dashboard/content/create');
  };

  const filteredContents = contents.filter(content => {
    const matchesSearch = content.title.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesStatus = statusFilter === 'all' || content.status === statusFilter;
    return matchesSearch && matchesStatus;
  });

  const getStatusBadge = (status: string) => {
    const styles = {
      published: "bg-green-100 text-green-700 border-green-200",
      scheduled: "bg-blue-100 text-blue-700 border-blue-200",
      draft: "bg-gray-100 text-gray-700 border-gray-200",
    };
    const icons = {
      published: <CheckCircle size={12} className="mr-1" />,
      scheduled: <Calendar size={12} className="mr-1" />,
      draft: <FileText size={12} className="mr-1" />,
    };
    
    const key = status as keyof typeof styles;
    return (
      <span className={`flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${styles[key] || styles.draft}`}>
        {icons[key]}
        {status.charAt(0).toUpperCase() + status.slice(1)}
      </span>
    );
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-[calc(100vh-100px)]">
        <Loader2 className="animate-spin text-blue-600" size={40} />
      </div>
    );
  }

  return (
    <div className="p-8 max-w-7xl mx-auto">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between mb-8 gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Content Library</h1>
          <p className="text-gray-500 mt-1">Manage, schedule, and publish your creative assets.</p>
        </div>
        <button 
          onClick={handleCreate}
          className="bg-blue-600 text-white px-5 py-2.5 rounded-xl hover:bg-blue-700 shadow-lg shadow-blue-600/20 transition-all flex items-center gap-2 font-medium"
        >
          <Plus size={20} /> Create Content
        </button>
      </div>

      {/* Filters & Controls */}
      <div className="bg-white p-4 rounded-2xl border border-gray-200 shadow-sm mb-6 flex flex-col md:flex-row gap-4 justify-between items-center">
        <div className="flex items-center gap-3 w-full md:w-auto">
          <div className="relative flex-1 md:w-80">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" size={18} />
            <input 
              type="text" 
              placeholder="Search content..." 
              className="w-full pl-10 pr-4 py-2 bg-gray-50 border border-gray-200 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none transition-all"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
          <div className="relative">
            <select 
              className="appearance-none bg-gray-50 border border-gray-200 text-gray-700 py-2 pl-4 pr-10 rounded-lg focus:ring-2 focus:ring-blue-500 outline-none cursor-pointer"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              <option value="all">All Status</option>
              <option value="draft">Drafts</option>
              <option value="scheduled">Scheduled</option>
              <option value="published">Published</option>
            </select>
            <Filter className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 pointer-events-none" size={16} />
          </div>
        </div>

        <div className="flex bg-gray-100 p-1 rounded-lg">
          <button 
            onClick={() => setViewMode('list')}
            className={`p-2 rounded-md transition-all ${viewMode === 'list' ? 'bg-white shadow text-gray-900' : 'text-gray-500 hover:text-gray-700'}`}
          >
            <ListIcon size={18} />
          </button>
          <button 
            onClick={() => setViewMode('grid')}
            className={`p-2 rounded-md transition-all ${viewMode === 'grid' ? 'bg-white shadow text-gray-900' : 'text-gray-500 hover:text-gray-700'}`}
          >
            <LayoutGrid size={18} />
          </button>
        </div>
      </div>

      {/* Content Grid/List */}
      {filteredContents.length === 0 ? (
        <div className="text-center py-20 bg-white rounded-2xl border border-dashed border-gray-200">
          <div className="w-16 h-16 bg-gray-50 rounded-full flex items-center justify-center mx-auto mb-4 text-gray-400">
            <FileText size={32} />
          </div>
          <h3 className="text-lg font-medium text-gray-900">No content found</h3>
          <p className="text-gray-500 mt-1">Try adjusting your search or create something new.</p>
        </div>
      ) : (
        <div className={viewMode === 'grid' ? "grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6" : "space-y-3"}>
          {filteredContents.map((content) => (
            <div 
              key={content.id}
              onClick={() => router.push(`/dashboard/studio?content_id=${content.id}`)} // Navigate to studio for editing
              className={`
                group bg-white border border-gray-200 rounded-xl overflow-hidden cursor-pointer transition-all hover:border-blue-300 hover:shadow-md
                ${viewMode === 'list' ? 'flex items-center p-4 gap-6' : 'flex flex-col'}
              `}
            >
              {/* Thumbnail / Icon */}
              <div className={`
                bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center text-gray-400
                ${viewMode === 'list' ? 'w-16 h-16 rounded-lg flex-shrink-0' : 'h-40 w-full border-b border-gray-100'}
              `}>
                {content.media_url ? (
                  <img src={content.media_url} alt="" className="w-full h-full object-cover" />
                ) : (
                  <FileText size={viewMode === 'list' ? 24 : 48} />
                )}
              </div>

              {/* Details */}
              <div className={`flex-1 ${viewMode === 'grid' ? 'p-5' : ''}`}>
                <div className="flex justify-between items-start mb-2">
                  <h3 className="font-semibold text-gray-900 group-hover:text-blue-600 transition-colors line-clamp-1">
                    {content.title || "Untitled Project"}
                  </h3>
                  {viewMode === 'grid' && (
                    <button className="text-gray-400 hover:text-gray-600">
                      <MoreHorizontal size={18} />
                    </button>
                  )}
                </div>
                
                <p className="text-sm text-gray-500 line-clamp-2 mb-4 h-10">
                  {content.body || "No description provided."}
                </p>

                <div className="flex items-center justify-between mt-auto">
                  <div className="flex items-center gap-3">
                    {getStatusBadge(content.status)}
                    {content.scheduled_at && (
                      <span className="text-xs text-gray-500 flex items-center gap-1">
                        <Clock size={12} />
                        {new Date(content.scheduled_at).toLocaleDateString()}
                      </span>
                    )}
                  </div>
                  
                  {viewMode === 'list' && (
                    <div className="flex items-center gap-4 text-sm text-gray-500">
                      <span>Created {new Date(content.created_at).toLocaleDateString()}</span>
                      <button className="p-2 hover:bg-gray-100 rounded-full">
                        <MoreHorizontal size={18} />
                      </button>
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
