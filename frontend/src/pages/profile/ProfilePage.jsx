import { UploadCloud } from 'lucide-react';
import PageHeader from '../../components/common/PageHeader';
import Card from '../../components/ui/Card';
import Badge from '../../components/ui/Badge';

export default function ProfilePage() {
  return (
    <div>
      <PageHeader
        title="User Profile & Resume"
        subtitle="Placeholder for GET/PUT /api/v1/users/me and POST /api/v1/resume/upload."
        badge={<Badge variant="indigo">Placeholder</Badge>}
      />

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <h2 className="text-base font-semibold text-white">
            Profile Preferences
          </h2>
          <p className="mt-1 text-sm text-slate-400">
            Users will configure target roles, locations, experience level, and
            skills here.
          </p>
        </Card>

        <Card className="border-dashed border-slate-700">
          <div className="flex flex-col items-center justify-center py-6 text-center">
            <UploadCloud className="mb-3 h-8 w-8 text-indigo-400" />
            <h2 className="text-base font-semibold text-white">
              Resume Upload (PDF)
            </h2>
            <p className="mt-1 text-xs text-slate-400">
              Parsed by the AI engine via PyMuPDF + spaCy (coming soon).
            </p>
          </div>
        </Card>
      </div>
    </div>
  );
}
