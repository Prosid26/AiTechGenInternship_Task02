/**
 * Sidebar navigation component for settings pages.
 */
import React from 'react';
import { NavLink } from 'react-router-dom';
import { clsx } from 'clsx';
import {
  Settings,
  Users,
  Key,
  Palette,
} from 'lucide-react';

const settingsNavigation = [
  { name: 'General', href: '/settings', icon: Settings },
  { name: 'Appearance', href: '/settings/appearance', icon: Palette },
  { name: 'Widget Keys', href: '/settings/keys', icon: Key },
  { name: 'Members', href: '/settings/members', icon: Users },
];

export const Sidebar: React.FC = () => {
  return (
    <aside className="w-64 bg-white border-r border-gray-200 h-full overflow-y-auto">
      <nav className="p-4 space-y-1">
        {settingsNavigation.map((item) => (
          <NavLink
            key={item.name}
            to={item.href}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                isActive
                  ? 'bg-primary-50 text-primary-700'
                  : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'
              )
            }
          >
            <item.icon size={20} />
            {item.name}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
};