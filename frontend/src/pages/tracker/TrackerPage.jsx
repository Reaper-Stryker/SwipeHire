import PageHeader from '../../components/common/PageHeader';
import Card from '../../components/ui/Card';
import Badge from '../../components/ui/Badge';

const columns = ['Saved', 'Applied', 'Interviewing', 'Offer / Rejected'];

export default function TrackerPage() {
  return (
    <div>
      <PageHeader
        title="Application Tracker"
        subtitle="Placeholder for GET /api/v1/applications — track every right-swiped opportunity."
        badge={<Badge variant="indigo">Placeholder</Badge>}
      />

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {columns.map((stage) => (
          <Card key={stage} className="min-h-[180px]">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-sm font-semibold text-white">{stage}</h2>
              <Badge>0</Badge>
            </div>
            <p className="text-xs text-slate-500">
              No items yet. Connect to the backend tracker API to populate.
            </p>
          </Card>
        ))}
      </div>
    </div>
  );
}
