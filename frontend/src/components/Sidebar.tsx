'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import {
  HomeIcon,
  DocumentPlusIcon,
  FolderOpenIcon,
  ScaleIcon,
} from '@heroicons/react/24/outline'
import clsx from 'clsx'

const navItems = [
  { href: '/', label: 'Dashboard', icon: HomeIcon },
  { href: '/processos/novo', label: 'Novo Processo', icon: DocumentPlusIcon },
]

export default function Sidebar() {
  const pathname = usePathname()

  return (
    <aside className="hidden md:flex md:flex-shrink-0">
      <div className="flex flex-col w-64 bg-gray-900">
        {/* Logo / App Name */}
        <div className="flex items-center h-16 px-4 bg-gray-800 border-b border-gray-700">
          <ScaleIcon className="h-8 w-8 text-blue-400 flex-shrink-0" />
          <div className="ml-3">
            <p className="text-white font-bold text-sm leading-tight">
              Assistente Documental
            </p>
            <p className="text-gray-400 text-xs">Tabelionato</p>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
          <p className="px-3 py-2 text-xs font-semibold text-gray-500 uppercase tracking-wider">
            Menu Principal
          </p>
          {navItems.map(({ href, label, icon: Icon }) => {
            const isActive =
              href === '/' ? pathname === '/' : pathname.startsWith(href)
            return (
              <Link
                key={href}
                href={href}
                className={clsx(
                  'flex items-center px-3 py-2.5 rounded-lg text-sm font-medium transition-colors duration-150',
                  isActive
                    ? 'bg-blue-600 text-white'
                    : 'text-gray-300 hover:bg-gray-700 hover:text-white',
                )}
              >
                <Icon className="h-5 w-5 flex-shrink-0" />
                <span className="ml-3">{label}</span>
              </Link>
            )
          })}

          <div className="pt-4">
            <p className="px-3 py-2 text-xs font-semibold text-gray-500 uppercase tracking-wider">
              Processos
            </p>
            <Link
              href="/"
              className={clsx(
                'flex items-center px-3 py-2.5 rounded-lg text-sm font-medium transition-colors duration-150',
                pathname.startsWith('/processos') && pathname !== '/processos/novo'
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-300 hover:bg-gray-700 hover:text-white',
              )}
            >
              <FolderOpenIcon className="h-5 w-5 flex-shrink-0" />
              <span className="ml-3">Todos os Processos</span>
            </Link>
          </div>
        </nav>

        {/* Footer */}
        <div className="px-4 py-4 border-t border-gray-700">
          <p className="text-xs text-gray-500 text-center">
            v0.1.0 — Sistema de Triagem
          </p>
        </div>
      </div>
    </aside>
  )
}
