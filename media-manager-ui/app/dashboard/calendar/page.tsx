"use client";

import React, { useState, useEffect } from "react";
import { API_URL } from '@/lib/config';
import { 
  Calendar as CalendarIcon, 
  ChevronLeft, 
  ChevronRight, 
  Clock, 
  CheckCircle, 
  AlertCircle,
  Filter,
  Plus,
  MoreHorizontal
} from "lucide-react";

// --- API Client ---
const getSchedules = async () => {
  const token = localStorage.getItem('token');
  const res = await fetch(`${API_URL}/content/schedules`, {
    headers: { 'Authorization': `Bearer ${token}` }
  });
  return res.json();
};

const getUnscheduledContent = async () => {
  const token = localStorage.getItem('token');
  const res = await fetch(`${API_URL}/content/`, {
    headers: { 'Authorization': `Bearer ${token}` }
  });
  if (!res.ok) return [];
  const data = await res.json();
  return data.filter((c: any) => !c.scheduled_at && c.status === 'draft');
};

// --- Components ---

const CalendarHeader = ({ currentDate, onPrev, onNext }: any) => (
  <div className="flex items-center justify-between mb-8">
    <div className="flex items-center gap-4">
      <h2 className="text-3xl font-bold text-gray-900">
        {currentDate.toLocaleString('default', { month: 'long', year: 'numeric' })}
      </h2>
      <div className="flex bg-white rounded-lg border border-gray-200 p-1 shadow-sm">
        <button onClick={onPrev} className="p-2 hover:bg-gray-50 rounded-md text-gray-600 transition-colors">
          <ChevronLeft size={20} />
        </button>
        <button onClick={onNext} className="p-2 hover:bg-gray-50 rounded-md text-gray-600 transition-colors">
          <ChevronRight size={20} />
        </button>
      </div>
    </div>
    <div className="flex gap-3">
      <button className="px-4 py-2 bg-white border border-gray-200 text-gray-700 rounded-lg hover:bg-gray-50 flex items-center gap-2 font-medium shadow-sm">
        <Filter size={18} /> Filter
      </button>
      <button className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 flex items-center gap-2 font-medium shadow-sm hover:shadow transition-all">
        <Plus size={18} /> New Event
      </button>
    </div>
  </div>
);

  const EventCard = ({ event }: { event: any }) => {
    const statusStyles = {
      scheduled: "bg-blue-50 text-blue-700 border-blue-200 hover:bg-blue-100",
      published: "bg-green-50 text-green-700 border-green-200 hover:bg-green-100",
      draft: "bg-gray-50 text-gray-700 border-gray-200 hover:bg-gray-100",
    };
    
    const styleClass = statusStyles[event.status as keyof typeof statusStyles] || statusStyles.draft;
    const isDetailedSchedule = event.type === 'schedule';

    return (
      <div className={`group text-xs p-2.5 mb-1.5 rounded-lg border ${styleClass} cursor-pointer transition-all shadow-sm hover:shadow-md`}>
        <div className="flex justify-between items-start">
          <div className="font-semibold truncate pr-2">{event.title || "Untitled"}</div>
          {event.status === 'published' && <CheckCircle size={12} className="text-green-600 flex-shrink-0" />}
        </div>
        <div className="flex items-center mt-1.5 opacity-80 justify-between">
          <div className="flex items-center">
            <Clock size={10} className="mr-1.5" />
            {new Date(event.publish_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
          </div>
          {isDetailedSchedule && (
             <span title="Multi-channel schedule" className="text-[10px] bg-white/50 px-1 rounded border border-current opacity-75">
               Multi
             </span>
          )}
        </div>
      </div>
    );
  };

export default function ContentCalendarPage() {
  const [currentDate, setCurrentDate] = useState(new Date());
  const [events, setEvents] = useState<any[]>([]);
  const [unscheduled, setUnscheduled] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getSchedules(), getUnscheduledContent()])
      .then(([schedulesData, unscheduledData]) => {
        setEvents(schedulesData);
        setUnscheduled(unscheduledData);
        setLoading(false);
      })
      .catch(err => {
        console.error(err);
        setLoading(false);
      });
  }, []);

  const getDaysInMonth = (date: Date) => {
    const year = date.getFullYear();
    const month = date.getMonth();
    const days = new Date(year, month + 1, 0).getDate();
    const firstDay = new Date(year, month, 1).getDay();
    return { days, firstDay };
  };

  const { days, firstDay } = getDaysInMonth(currentDate);
  const daysArray = Array.from({ length: days }, (_, i) => i + 1);
  const blanksArray = Array.from({ length: firstDay }, (_, i) => i);

  const handlePrevMonth = () => {
    setCurrentDate(new Date(currentDate.getFullYear(), currentDate.getMonth() - 1, 1));
  };

  const handleNextMonth = () => {
    setCurrentDate(new Date(currentDate.getFullYear(), currentDate.getMonth() + 1, 1));
  };

  const getEventsForDay = (day: number) => {
    return events.filter(e => {
      const d = new Date(e.publish_at);
      return d.getDate() === day && 
             d.getMonth() === currentDate.getMonth() && 
             d.getFullYear() === currentDate.getFullYear();
    });
  };

  return (
    <div className="max-w-7xl mx-auto py-8 px-6 flex gap-8">
      <div className="flex-1">
        <CalendarHeader 
          currentDate={currentDate} 
          onPrev={handlePrevMonth} 
          onNext={handleNextMonth} 
        />

        <div className="bg-white rounded-2xl shadow-xl border border-gray-200 overflow-hidden">
          <div className="grid grid-cols-7 border-b border-gray-200 bg-gray-50">
            {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(day => (
              <div key={day} className="py-4 text-center text-sm font-semibold text-gray-500 uppercase tracking-wider">
                {day}
              </div>
            ))}
          </div>

          <div className="grid grid-cols-7 auto-rows-fr bg-gray-200 gap-px">
            {/* Blank Days */}
            {blanksArray.map((_, i) => (
              <div key={`blank-${i}`} className="bg-gray-50/50 min-h-[140px]" />
            ))}

            {/* Calendar Days */}
            {daysArray.map(day => {
              const dayEvents = getEventsForDay(day);
              const isToday = 
                day === new Date().getDate() && 
                currentDate.getMonth() === new Date().getMonth() && 
                currentDate.getFullYear() === new Date().getFullYear();

              return (
                <div key={day} className={`bg-white min-h-[140px] p-3 transition-colors hover:bg-gray-50 group relative ${isToday ? 'bg-blue-50/30' : ''}`}>
                  <div className="flex justify-between items-start mb-2">
                    <span className={`
                      w-7 h-7 flex items-center justify-center rounded-full text-sm font-medium
                      ${isToday ? 'bg-blue-600 text-white shadow-md' : 'text-gray-700 group-hover:bg-gray-200'}
                    `}>
                      {day}
                    </span>
                    <button className="opacity-0 group-hover:opacity-100 p-1 hover:bg-gray-200 rounded text-gray-400 transition-all">
                      <Plus size={14} />
                    </button>
                  </div>
                  
                  <div className="space-y-1">
                    {dayEvents.map(event => (
                      <EventCard key={event.id} event={event} />
                    ))}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Unscheduled Sidebar */}
      <div className="w-80 flex-shrink-0">
        <div className="bg-white rounded-2xl shadow-lg border border-gray-200 p-6 h-full">
          <h3 className="font-bold text-gray-900 mb-4 flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-gray-400"></div>
            Unscheduled Drafts
          </h3>
          <div className="space-y-3 overflow-y-auto max-h-[calc(100vh-200px)] pr-2">
            {unscheduled.length === 0 ? (
              <p className="text-sm text-gray-500 italic">No unscheduled drafts.</p>
            ) : (
              unscheduled.map(item => (
                <div key={item.id} className="p-3 rounded-lg border border-gray-200 bg-gray-50 hover:bg-white hover:shadow-md transition-all cursor-grab active:cursor-grabbing">
                  <h4 className="font-medium text-gray-900 text-sm mb-1">{item.title}</h4>
                  <p className="text-xs text-gray-500 line-clamp-2">{item.body || "No description"}</p>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
