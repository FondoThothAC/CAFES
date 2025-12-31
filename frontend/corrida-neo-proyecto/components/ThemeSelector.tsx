import React, { useState, useRef, useEffect } from 'react';
import { Theme } from '../types';
import { THEMES } from '../constants';

interface ThemeSelectorProps {
    currentTheme: Theme;
    onThemeChange: (themeName: string) => void;
}

export const ThemeSelector: React.FC<ThemeSelectorProps> = ({ currentTheme, onThemeChange }) => {
    const [isOpen, setIsOpen] = useState(false);
    const dropdownRef = useRef<HTMLDivElement>(null);

    // Close dropdown when clicking outside
    useEffect(() => {
        const handleClickOutside = (event: MouseEvent) => {
            if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
                setIsOpen(false);
            }
        };
        document.addEventListener('mousedown', handleClickOutside);
        return () => document.removeEventListener('mousedown', handleClickOutside);
    }, []);

    return (
        <div className="relative" ref={dropdownRef}>
            <button
                onClick={() => setIsOpen(!isOpen)}
                className="flex items-center gap-2 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 rounded-md px-3 py-2 text-sm hover:bg-gray-50 dark:hover:bg-gray-600 transition-colors"
                title="Cambiar Tema Visual"
            >
                <div className="flex gap-1">
                    <div className="w-3 h-3 rounded-full" style={{ backgroundColor: currentTheme.colors.chart[0] }}></div>
                    <div className="w-3 h-3 rounded-full" style={{ backgroundColor: currentTheme.colors.chart[1] }}></div>
                    <div className="w-3 h-3 rounded-full" style={{ backgroundColor: currentTheme.colors.chart[2] }}></div>
                </div>
                <span className="hidden sm:inline">{currentTheme.name}</span>
                <svg xmlns="http://www.w3.org/2000/svg" className="h-4 w-4 text-gray-500" viewBox="0 0 20 20" fill="currentColor">
                    <path fillRule="evenodd" d="M5.293 7.293a1 1 0 011.414 0L10 10.586l3.293-3.293a1 1 0 111.414 1.414l-4 4a1 1 0 01-1.414 0l-4-4a1 1 0 010-1.414z" clipRule="evenodd" />
                </svg>
            </button>

            {isOpen && (
                <div className="absolute right-0 mt-2 w-56 bg-white dark:bg-gray-800 rounded-md shadow-lg z-50 border border-gray-200 dark:border-gray-700 max-h-96 overflow-y-auto">
                    <div className="py-1">
                        {THEMES.map((theme) => (
                            <button
                                key={theme.name}
                                onClick={() => {
                                    onThemeChange(theme.name);
                                    setIsOpen(false);
                                }}
                                className={`w-full text-left px-4 py-2 text-sm flex items-center justify-between hover:bg-gray-100 dark:hover:bg-gray-700 ${currentTheme.name === theme.name ? 'bg-gray-100 dark:bg-gray-700 font-semibold text-blue-600 dark:text-blue-400' : 'text-gray-700 dark:text-gray-200'
                                    }`}
                            >
                                <span>{theme.name}</span>
                                <div className="flex gap-1">
                                    {theme.colors.chart.slice(0, 3).map((color, idx) => (
                                        <div key={idx} className="w-3 h-3 rounded-full border border-gray-200 dark:border-gray-600" style={{ backgroundColor: color }}></div>
                                    ))}
                                </div>
                            </button>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
};
