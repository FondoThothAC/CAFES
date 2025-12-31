import React, { useEffect, useState } from 'react';

interface AILoaderProps {
    onLoadData: (data: any) => void;
}

export const AILoader: React.FC<AILoaderProps> = ({ onLoadData }) => {
    const [projectId, setProjectId] = useState<number | null>(null);
    const [project, setProject] = useState<any>(null);
    const [loading, setLoading] = useState(false);
    const [hasAIdata, setHasAIData] = useState(false);

    useEffect(() => {
        const params = new URLSearchParams(window.location.search);
        const pid = params.get('project_id');
        if (pid) {
            setProjectId(parseInt(pid));
            fetchProject(parseInt(pid));
        }
    }, []);

    const fetchProject = async (id: number) => {
        try {
            const res = await fetch(`/api/projects/detail/${id}`);
            if (res.ok) {
                const data = await res.json();
                setProject(data);
                if (data.financial_data_json) {
                    setHasAIData(true);
                }
            }
        } catch (e) {
            console.error("Error fetching project:", e);
        }
    };

    const handleLoad = () => {
        if (!project || !project.financial_data_json) return;

        try {
            const aiData = JSON.parse(project.financial_data_json);

            // Validate basic structure
            if (aiData.products || aiData.investmentItems) {
                if (confirm("¿Deseas reemplazar los datos actuales con las sugerencias de la IA? Esto sobrescribirá tu escenario actual.")) {
                    onLoadData(aiData);
                }
            } else {
                alert("El formato de los datos de IA no es válido.");
            }
        } catch (e) {
            console.error("Error parsing AI JSON:", e);
            alert("Error al procesar los datos de la IA.");
        }
    };

    if (!projectId) return null; // Not connected to a project

    return (
        <div className="flex items-center gap-2">
            {hasAIdata ? (
                <button
                    onClick={handleLoad}
                    className="flex items-center gap-2 px-3 py-1.5 bg-purple-600 hover:bg-purple-700 text-white rounded-md text-sm font-medium transition-colors shadow-sm"
                    title="Cargar estimaciones generadas por la IA"
                >
                    ✨ Cargar Datos IA
                </button>
            ) : (
                <span className="text-xs text-gray-500 italic">
                    (Genera datos con IA en el Dashboard)
                </span>
            )}
        </div>
    );
};
