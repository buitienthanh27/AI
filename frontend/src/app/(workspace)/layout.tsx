import { redirect } from 'next/navigation';

export default function WorkspaceLayout({ children }: { children: React.ReactNode }) {
  // Redirect old legacy UI URLs to the new Platform Studio Enterprise UI
  redirect('/org/default/workspace/07-agriculture-eudr/dashboard');
}
