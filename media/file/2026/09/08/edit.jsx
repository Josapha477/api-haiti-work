import { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Briefcase,
  Plus,
  X,
  FileText,
  DollarSign,
  Calendar,
  Tag,
  Upload,
  ChevronLeft,
  Clock,
  AlertCircle,
  CheckCircle,
  Loader2
} from 'lucide-react';
import { useAuth } from '@/hooks/useAuth';
import { useToast } from '@/hooks/useToast';
import { validateProjectForm } from '@/utils/validators';
import { endpointServices } from '@/services/endpointService';
import Button from '@/components/ui/Button';
import Card from '@/components/ui/Card';
import Badge from '@/components/ui/Badge';
import Loader from '@/components/ui/Loader';
import { CATEGORIES, AVAILABLE_SKILLS, PROJECTS } from '@/data/constants';
import { cn, simulateDelay } from '@/utils/formatters';

/**
 * Modifier un projet — formulaire pré-rempli
 * Même structure que ProjectClientCreate, avec chargement des données existantes.
 */
export default function ProjectClientEdit() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { currentUser } = useAuth();
  const toast = useToast();
  const fileInputRef = useRef(null);
  const [ project, setProject ] = useState([]);
  const [categoryQuery, setCategoryQuery ] = useState([]);
  const [ skillsQuery, setSkillsQuery ] = useState( [] );
  
  const [ formData, setFormData ] = useState(
    {
      id: project?.id || "",
      title: project?.title || "",
      description: project?.description || "",
      category: project?.category || "",
      type: project?.type || "",
      budget_min: project?.budget_min || "",
      budget_max: project?.budget_max || "",
      hourly_rate: project?.hourly_rate || "",
      deadline: project?.deadline || "",
      skills: project?.skills || "",
      file: project?.file || "",
      existingFile: project?.file || null
    }
  );
  

  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState();
  const [saving, setSaving] = useState(false);
  const [skillInput, setSkillInput] = useState('');
  const [showSkillSuggestions, setShowSkillSuggestions] = useState(false);
  const [showCategoryDropdown, setShowCategoryDropdown] = useState(false);
  const [dragActive, setDragActive] = useState(false);

  
  useEffect( () =>
  {
    const loadProject = async () =>
    {
      try
      {
        const response = await endpointServices.getMyProject( id );
        setProject( response.data )
      } catch ( error )
      {
        console.log( error )
      } finally
      {
        setLoading( false );
      }
    };
  
    loadProject();
  }, [ id ] );

  
  useEffect( () =>
    {
      async function loadCategoryandSkills ()
      {
        try {
          const [ category, skills ] = await Promise.all( [
            endpointServices.getCategories(),
            endpointServices.getSkills()
          ] );
          setCategoryQuery(category.data);
          setSkillsQuery( skills.data);
          console.log(category.data, skills.data)
        } catch (error) {
          console.log( error );
        }
      }
      loadCategoryandSkills();
    }, [])

  // ── Handlers (identiques à Create) ──

  const handleChange = (e) => {
    const { name, value, type, files } = e.target;
    if (type === 'file') {
      setFormData((prev) => ({ ...prev, [name]: files[0] || null }));
    } else {
      setFormData((prev) => ({ ...prev, [name]: value }));
    }
    if (errors[name]) setErrors((prev) => ({ ...prev, [name]: '' }));
  };

  const handleTypeChange = (type) => {
    setFormData((prev) => ({ ...prev, type, hourly_rate: '' }));
    if (errors.hourly_rate) setErrors((prev) => ({ ...prev, hourly_rate: '' }));
  };

  const handleCategorySelect = (catId) => {
    setFormData((prev) => ({ ...prev, category: catId }));
    setShowCategoryDropdown(false);
  };

  const handleAddSkill = ( skill ) =>
  {
    if ( skill && !formData.skills.some( ( s ) => s.id === skill.id ) )
    {
      setFormData( ( prev ) => ( { ...prev, skills: [ ...prev.skills, skill ] } ) );
    }
    setSkillInput( '' );
    setShowSkillSuggestions( false );
    if ( errors.skills )
    {
      setErrors( ( prev ) => ( { ...prev, skills: '' } ) );
    }
  };

  const handleRemoveSkill = ( skillToRemove ) =>
  {
    setFormData( ( prev ) => ( {
      ...prev,
      skills: prev.skills.filter( ( s ) => s.id !== skillToRemove ),
    } ) );
  };

  const handleFileDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFormData((prev) => ({ ...prev, file: e.dataTransfer.files[0] }));
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(e.type === 'dragenter' || e.type === 'dragover');
  };

  const filteredSkills = skillsQuery.filter(
    ( skill ) =>
      skill.name?.toLowerCase().includes( skillInput.toLowerCase() ) &&
      !formData.skills.some( ( s ) => s.id === skill.id )
  ).slice( 0, 6 );


  const selectedCategory = categoryQuery.find(
    ( c ) => c.id === Number( formData.category.id )
  );

  // ── Soumission ──

  const handleSubmit = async (e) => {
    e.preventDefault();

    const validation = validateProjectForm(formData);
    if (!validation.isValid) {
      setErrors(validation.errors);
      const firstError = document.querySelector('[data-error="true"]');
      firstError?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }

    setSaving(true);

    try {
      await simulateDelay(1200);

      // Mettre à jour dans localStorage
      const stored = JSON.parse(localStorage.getItem('mock_projects') || '[]');
      const updated = stored.map((p) =>
        p.id === Number(id)
          ? {
              ...p,
              title: formData.title,
              description: formData.description,
              category: selectedCategory?.name || p.category,
              type: formData.type,
              budget: {
                min: Number(formData.budget_min),
                max: Number(formData.budget_max),
              },
              hourly_rate: formData.type === 'hourly' ? Number(formData.hourly_rate) : null,
              deadline: formData.deadline,
              skills: [...formData.skills],
            }
          : p
      );
      localStorage.setItem('mock_projects', JSON.stringify(updated));

      toast.success('Projet mis à jour avec succès !');
      navigate(`/my-projects/${id}`);
    } catch (error) {
      console.error(error);
      toast.error("Erreur lors de la mise à jour.");
      setErrors({ general: "Une erreur est survenue." });
    } finally {
      setSaving(false);
    }
  };

  if (loading || !formData) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <Loader size="lg" text="Chargement..." />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 pb-20 lg:pb-8">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <button
            onClick={() => navigate(-1)}
            className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 mb-4 transition-colors"
          >
            <ChevronLeft className="w-4 h-4" />
            Retour
          </button>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Modifier le projet
          </h1>
          <p className="text-gray-600">
            Mets à jour les informations de ton projet.
          </p>
        </div>

        {errors.general && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-red-600 shrink-0 mt-0.5" />
            <p className="text-sm text-red-700">{errors.general}</p>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-8">
          {/* ── Section 1 : Informations de base ── */}
          <Card>
            <Card.Header>
              <div className="flex items-center gap-2">
                <FileText className="w-5 h-5 text-primary-600" />
                <h2 className="text-lg font-semibold text-gray-900">
                  Informations de base
                </h2>
              </div>
            </Card.Header>

            <Card.Body className="space-y-6">
              {/* Titre */}
              <div>
                <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-1">
                  Titre du projet <span className="text-red-500">*</span>
                </label>
                <input
                  type="text" id="title" name="title"
                  value={formData.title}
                  onChange={handleChange}
                  placeholder="Ex: Refonte complète de mon site e-commerce"
                  maxLength={255}
                  data-error={!!errors.title}
                  className={cn(
                    'w-full px-4 py-2.5 rounded-lg border bg-white text-gray-900 placeholder-gray-400',
                    'focus:outline-none focus:ring-2 focus:ring-primary-500',
                    errors.title ? 'border-red-300 focus:ring-red-500' : 'border-gray-300'
                  )}
                />
                <div className="flex items-center justify-between mt-1">
                  {errors.title ? <p className="text-xs text-red-600">{errors.title}</p> : <span />}
                  <span className="text-xs text-gray-400">{formData.title.length}/255</span>
                </div>
              </div>

              {/* Description */}
              <div>
                <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-1">
                  Description détaillée <span className="text-red-500">*</span>
                </label>
                <textarea
                  id="description" name="description"
                  value={formData.description}
                  onChange={handleChange}
                  placeholder="Décris ton projet en détail..."
                  rows={6}
                  data-error={!!errors.description}
                  className={cn(
                    'w-full px-4 py-2.5 rounded-lg border bg-white text-gray-900 placeholder-gray-400 resize-y',
                    'focus:outline-none focus:ring-2 focus:ring-primary-500',
                    errors.description ? 'border-red-300 focus:ring-red-500' : 'border-gray-300'
                  )}
                />
                {errors.description && <p className="text-xs text-red-600 mt-1">{errors.description}</p>}
              </div>

              {/* Catégorie */}
              <div className="relative">
                <label className="block text-sm font-medium text-gray-700 mb-1">Catégorie</label>
                <button
                  type="button"
                  onClick={() => setShowCategoryDropdown(!showCategoryDropdown)}
                  className={cn(
                    'w-full px-4 py-2.5 rounded-lg border bg-white text-left',
                    'focus:outline-none focus:ring-2 focus:ring-primary-500',
                    'transition-all duration-200 flex items-center justify-between'
                  )}
                >
                  <span className={selectedCategory ? 'text-gray-900' : 'text-gray-400'}>
                    {selectedCategory?.name || 'Sélectionne une catégorie'}
                  </span>
                  <ChevronLeft className={cn('w-4 h-4 text-gray-400 transition-transform', showCategoryDropdown && '-rotate-90')} />
                </button>
                {showCategoryDropdown && (
                  <div className="absolute z-10 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg max-h-60 overflow-auto">
                    {categoryQuery.map((cat) => (
                      <button
                        key={cat.id} type="button"
                        onClick={() => handleCategorySelect(cat.id)}
                        className={cn(
                          'w-full px-4 py-2.5 text-left hover:bg-gray-50 transition-colors flex items-center justify-between',
                          formData.category === cat.id && 'bg-primary-50 text-primary-700'
                        )}
                      >
                        <span>{cat.name}</span>
                        {formData.category === cat.id && <CheckCircle className="w-4 h-4 text-primary-600" />}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            </Card.Body>
          </Card>

          {/* ── Section 2 : Budget & Type ── */}
          <Card>
            <Card.Header>
              <div className="flex items-center gap-2">
                <DollarSign className="w-5 h-5 text-primary-600" />
                <h2 className="text-lg font-semibold text-gray-900">Budget et type de contrat</h2>
              </div>
            </Card.Header>

            <Card.Body className="space-y-6">
              {/* Type */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Type de contrat <span className="text-red-500">*</span>
                </label>
                <div className="grid grid-cols-2 gap-3">
                  <button type="button" onClick={() => handleTypeChange('fixed')}
                    className={cn(
                      'px-4 py-3 rounded-lg border-2 text-sm font-medium transition-all',
                      formData.type === 'fixed' ? 'border-primary-600 bg-primary-50 text-primary-700' : 'border-gray-200 text-gray-600 hover:border-gray-300'
                    )}>
                    <div className="flex flex-col items-center gap-1"><Briefcase className="w-5 h-5" />Prix fixe</div>
                  </button>
                  <button type="button" onClick={() => handleTypeChange('hourly')}
                    className={cn(
                      'px-4 py-3 rounded-lg border-2 text-sm font-medium transition-all',
                      formData.type === 'hourly' ? 'border-primary-600 bg-primary-50 text-primary-700' : 'border-gray-200 text-gray-600 hover:border-gray-300'
                    )}>
                    <div className="flex flex-col items-center gap-1"><Clock className="w-5 h-5" />Taux horaire</div>
                  </button>
                </div>
              </div>

              {/* Budget min/max */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label htmlFor="budget_min" className="block text-sm font-medium text-gray-700 mb-1">
                    Budget minimum (HTG) <span className="text-red-500">*</span>
                  </label>
                  <div className="relative">
                    <DollarSign className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                    <input type="number" id="budget_min" name="budget_min" value={formData.budget_min}
                      onChange={handleChange} placeholder="5000" min="0" step="1"
                      data-error={!!errors.budget_min}
                      className={cn('w-full pl-10 pr-4 py-2.5 rounded-lg border bg-white', errors.budget_min ? 'border-red-300 focus:ring-red-500' : 'border-gray-300', 'focus:outline-none focus:ring-2 focus:ring-primary-500')} />
                  </div>
                  {errors.budget_min && <p className="text-xs text-red-600 mt-1">{errors.budget_min}</p>}
                </div>
                <div>
                  <label htmlFor="budget_max" className="block text-sm font-medium text-gray-700 mb-1">
                    Budget maximum (HTG) <span className="text-red-500">*</span>
                  </label>
                  <div className="relative">
                    <DollarSign className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                    <input type="number" id="budget_max" name="budget_max" value={formData.budget_max}
                      onChange={handleChange} placeholder="15000" min="0" step="1"
                      data-error={!!errors.budget_max}
                      className={cn('w-full pl-10 pr-4 py-2.5 rounded-lg border bg-white', errors.budget_max ? 'border-red-300 focus:ring-red-500' : 'border-gray-300', 'focus:outline-none focus:ring-2 focus:ring-primary-500')} />
                  </div>
                  {errors.budget_max && <p className="text-xs text-red-600 mt-1">{errors.budget_max}</p>}
                </div>
              </div>

              {/* Taux horaire conditionnel */}
              {formData.type === 'hourly' && (
                <div>
                  <label htmlFor="hourly_rate" className="block text-sm font-medium text-gray-700 mb-1">
                    Taux horaire estimé (HTG) <span className="text-red-500">*</span>
                  </label>
                  <div className="relative">
                    <Clock className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                    <input type="number" id="hourly_rate" name="hourly_rate" value={formData.hourly_rate}
                      onChange={handleChange} placeholder="250" min="0" step="1"
                      data-error={!!errors.hourly_rate}
                      className={cn('w-full pl-10 pr-4 py-2.5 rounded-lg border bg-white animate-fadeIn', errors.hourly_rate ? 'border-red-300 focus:ring-red-500' : 'border-gray-300', 'focus:outline-none focus:ring-2 focus:ring-primary-500')} />
                  </div>
                  {errors.hourly_rate && <p className="text-xs text-red-600 mt-1">{errors.hourly_rate}</p>}
                </div>
              )}

              {/* Deadline */}
              <div>
                <label htmlFor="deadline" className="block text-sm font-medium text-gray-700 mb-1">Deadline souhaitée</label>
                <div className="relative">
                  <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
                  <input type="date" id="deadline" name="deadline" value={formData.deadline}
                    onChange={handleChange}
                    className={cn('w-full pl-10 pr-4 py-2.5 rounded-lg border bg-white', errors.deadline ? 'border-red-300 focus:ring-red-500' : 'border-gray-300', 'focus:outline-none focus:ring-2 focus:ring-primary-500')} />
                </div>
                {errors.deadline && <p className="text-xs text-red-600 mt-1">{errors.deadline}</p>}
              </div>
            </Card.Body>
          </Card>

          {/* ── Section 3 : Compétences ── */}
          <Card>
            <Card.Header>
              <div className="flex items-center gap-2">
                <Tag className="w-5 h-5 text-primary-600" />
                <h2 className="text-lg font-semibold text-gray-900">Compétences requises</h2>
              </div>
            </Card.Header>
            <Card.Body className="space-y-4">
              <div className="relative">
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Ajouter des compétences <span className="text-red-500">*</span>
                </label>
<div className="relative">
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Ajouter des compétences <span className="text-red-500">*</span>
                </label>
                <div className="relative">
                  <input type="text" value={skillInput}
                    onChange={(e) => { setSkillInput(e.target.value); setShowSkillSuggestions(true); }}
                    onFocus={() => setShowSkillSuggestions(true)}
                    onKeyDown={(e) => { if (e.key === 'Enter' && skillInput.trim()) { e.preventDefault(); handleAddSkill(skillInput.trim()); }}}
                    placeholder="Tape une compétence et appuie sur Entrée..."
                    className={cn('w-full px-4 py-2.5 rounded-lg border bg-white', errors.skills ? 'border-red-300 focus:ring-red-500' : 'border-gray-300', 'focus:outline-none focus:ring-2 focus:ring-primary-500')} />
                  <button type="button" onClick={() => skillInput.trim() && handleAddSkill(skillInput.trim())}
                    className="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 rounded-md bg-primary-100 text-primary-600 hover:bg-primary-200">
                    <Plus className="w-4 h-4" />
                  </button>
                </div>
                {showSkillSuggestions && skillInput && filteredSkills.length > 0 && (
                  <div className="absolute z-10 w-full mt-1 bg-white border border-gray-200 rounded-lg shadow-lg">
                    {filteredSkills.map((skill) => (
                      <button key={skill.id} type="button" onClick={() => handleAddSkill(skill.id)}
                        className="w-full px-4 py-2 text-left hover:bg-gray-50 text-sm">{skill.name}</button>
                    ))}
                  </div>
                )}
              </div>
              {errors.skills && <p className="text-xs text-red-600">{errors.skills}</p>}
              {formData.skills.length > 0 && (
                <div className="flex flex-wrap gap-2">
                  {formData.skills.map((skill) => (
                    <Badge key={skill.id} color="indigo" icon={Tag}>
                      {skill.name}
                      <button type="button" onClick={() => handleRemoveSkill(skill.id)}
                        className="ml-1 p-0.5 rounded-full hover:bg-indigo-200"><X className="w-3 h-3" /></button>
                    </Badge>
                  ))}
                </div>
              )}
            </Card.Body>
          </Card>

          {/* ── Section 4 : Fichier ── */}
          <Card>
            <Card.Header>
              <div className="flex items-center gap-2">
                <Upload className="w-5 h-5 text-primary-600" />
                <h2 className="text-lg font-semibold text-gray-900">Fichier joint (optionnel)</h2>
              </div>
            </Card.Header>
            <Card.Body>
              <div onDragEnter={handleDrag} onDragLeave={handleDrag} onDragOver={handleDrag} onDrop={handleFileDrop}
                onClick={() => fileInputRef.current?.click()}
                className={cn('border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all',
                  dragActive ? 'border-primary-500 bg-primary-50' : 'border-gray-300 hover:border-gray-400 bg-gray-50')}>
                <Upload className="w-10 h-10 text-gray-400 mx-auto mb-3" />
                <p className="text-sm font-medium text-gray-700 mb-1">Glisse-dépose un fichier ici, ou clique pour sélectionner</p>
                <p className="text-xs text-gray-500">PDF, DOC, DOCX, JPG, PNG — max 10 Mo</p>
                <input ref={fileInputRef} type="file" name="file" onChange={handleChange}
                  accept=".pdf,.doc,.docx,.jpg,.jpeg,.png" className="hidden" />
              </div>
              {formData.file && (
                <div className="mt-4 p-3 bg-gray-50 rounded-lg flex items-center justify-between">
                  <div className="flex items-center gap-3">
                    <FileText className="w-5 h-5 text-primary-600" />
                    <div>
                      <p className="text-sm font-medium text-gray-900">{formData.file.name}</p>
                      <p className="text-xs text-gray-500">{(formData.file.size / 1024 / 1024).toFixed(2)} Mo</p>
                    </div>
                  </div>
                  <button type="button" onClick={() => setFormData((prev) => ({ ...prev, file: null }))}
                    className="p-1.5 rounded-lg text-gray-400 hover:text-red-600 hover:bg-red-50"><X className="w-4 h-4" /></button>
                </div>
              )}
              {formData.existingFile && !formData.file && (
                <div className="mt-4 p-3 bg-gray-50 rounded-lg flex items-center gap-3">
                  <FileText className="w-5 h-5 text-primary-600" />
                  <p className="text-sm text-gray-600">Fichier existant conservé</p>
                </div>
              )}
            </Card.Body>
          </Card>

          {/* ── Actions ── */}
          <div className="flex items-center justify-end gap-4 pt-4">
            <Button type="button" variant="secondary" onClick={() => navigate(-1)} disabled={saving}>Annuler</Button>
            <Button type="submit" disabled={saving}>
              <Loader2 className={cn('w-4 h-4', saving && 'animate-spin')} />
              Enregistrer les modifications
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
