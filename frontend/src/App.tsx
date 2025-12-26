import { useAuth0 } from '@auth0/auth0-react';
import { Dashboard } from '@/pages/Dashboard';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';

function App() {
  const { isLoading, isAuthenticated, loginWithRedirect } = useAuth0();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <div className="text-lg">Loading...</div>
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-background">
        <Card className="w-[400px]">
          <CardHeader className="text-center">
            <CardTitle className="text-3xl">Expense Tracker</CardTitle>
            <CardDescription>
              Track your expenses, manage budgets, and gain insights into your spending habits.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-4">
            <Button onClick={() => loginWithRedirect()} size="lg">
              Sign In / Sign Up
            </Button>
            <div className="text-sm text-muted-foreground text-center">
              <p>Features:</p>
              <ul className="list-disc list-inside text-left mt-2 space-y-1">
                <li>Track expenses by category</li>
                <li>Set monthly budgets</li>
                <li>View spending analytics</li>
                <li>Manage recurring expenses</li>
                <li>Dark mode support</li>
              </ul>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  return <Dashboard />;
}

export default App;
