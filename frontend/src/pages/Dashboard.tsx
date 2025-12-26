import { useState, useEffect } from 'react';
import { useAuth0 } from '@auth0/auth0-react';
import { api, setAuthToken } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ExpenseForm } from '@/components/ExpenseForm';
import { ExpenseList } from '@/components/ExpenseList';
import { MonthlyOverview } from '@/components/MonthlyOverview';
import { BudgetManager } from '@/components/BudgetManager';
import { useTheme } from '@/components/theme-provider';
import { Category, Expense, Budget, MonthlyOverview as MonthlyOverviewType, ExpenseFormData } from '@/types';
import { Plus, Moon, Sun, LogOut, Search } from 'lucide-react';
import { format } from 'date-fns';

export function Dashboard() {
  const { user, logout, getAccessTokenSilently } = useAuth0();
  const { theme, setTheme } = useTheme();

  const [categories, setCategories] = useState<Category[]>([]);
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [filteredExpenses, setFilteredExpenses] = useState<Expense[]>([]);
  const [budget, setBudget] = useState<Budget | null>(null);
  const [overview, setOverview] = useState<MonthlyOverviewType | null>(null);

  const [isExpenseFormOpen, setIsExpenseFormOpen] = useState(false);
  const [editingExpense, setEditingExpense] = useState<Expense | undefined>(undefined);

  const [currentMonth, setCurrentMonth] = useState(format(new Date(), 'yyyy-MM'));
  const [filterCategory, setFilterCategory] = useState<string>('all');
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    initializeAuth();
  }, []);

  useEffect(() => {
    if (categories.length > 0) {
      loadExpenses();
      loadBudget();
      loadOverview();
    }
  }, [currentMonth, categories]);

  useEffect(() => {
    filterExpenses();
  }, [expenses, filterCategory, searchQuery]);

  const initializeAuth = async () => {
    try {
      const token = await getAccessTokenSilently();
      setAuthToken(token);
      await loadUserData();
      await loadCategories();
    } catch (error) {
      console.error('Auth error:', error);
    }
  };

  const loadUserData = async () => {
    try {
      await api.get('/auth/me');
    } catch (error) {
      console.error('Failed to load user:', error);
    }
  };

  const loadCategories = async () => {
    try {
      const response = await api.get('/categories');
      setCategories(response.data);
    } catch (error) {
      console.error('Failed to load categories:', error);
    }
  };

  const loadExpenses = async () => {
    try {
      const response = await api.get('/expenses', {
        params: { month: currentMonth }
      });
      setExpenses(response.data);
    } catch (error) {
      console.error('Failed to load expenses:', error);
    }
  };

  const loadBudget = async () => {
    try {
      const response = await api.get(`/budgets/${currentMonth}`);
      setBudget(response.data);
    } catch (error) {
      setBudget(null);
    }
  };

  const loadOverview = async () => {
    try {
      const response = await api.get(`/analytics/monthly/${currentMonth}`);
      setOverview(response.data);
    } catch (error) {
      console.error('Failed to load overview:', error);
    }
  };

  const filterExpenses = () => {
    let filtered = [...expenses];

    if (filterCategory !== 'all') {
      filtered = filtered.filter(exp => exp.category_id === parseInt(filterCategory));
    }

    if (searchQuery) {
      filtered = filtered.filter(exp =>
        exp.description.toLowerCase().includes(searchQuery.toLowerCase())
      );
    }

    setFilteredExpenses(filtered);
  };

  const handleAddExpense = async (data: ExpenseFormData) => {
    try {
      if (editingExpense) {
        await api.put(`/expenses/${editingExpense.id}`, data);
      } else {
        await api.post('/expenses', data);
      }
      setIsExpenseFormOpen(false);
      setEditingExpense(undefined);
      await loadExpenses();
      await loadOverview();
    } catch (error) {
      console.error('Failed to save expense:', error);
    }
  };

  const handleEditExpense = (expense: Expense) => {
    setEditingExpense(expense);
    setIsExpenseFormOpen(true);
  };

  const handleDeleteExpense = async (id: number) => {
    if (!confirm('Are you sure you want to delete this expense?')) return;

    try {
      await api.delete(`/expenses/${id}`);
      await loadExpenses();
      await loadOverview();
    } catch (error) {
      console.error('Failed to delete expense:', error);
    }
  };

  const handleSaveBudget = async (amount: number) => {
    try {
      if (budget) {
        await api.put(`/budgets/${currentMonth}`, { amount });
      } else {
        await api.post('/budgets', { month: currentMonth, amount });
      }
      await loadBudget();
      await loadOverview();
    } catch (error) {
      console.error('Failed to save budget:', error);
    }
  };

  const handleAddCategory = async (name: string) => {
    try {
      await api.post('/categories', { name });
      await loadCategories();
    } catch (error) {
      console.error('Failed to add category:', error);
    }
  };

  const handleGenerateRecurring = async () => {
    try {
      await api.post('/expenses/generate-recurring');
      await loadExpenses();
      await loadOverview();
      alert('Recurring expenses generated successfully!');
    } catch (error) {
      console.error('Failed to generate recurring expenses:', error);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <h1 className="text-2xl font-bold">Expense Tracker</h1>
            <div className="flex items-center gap-4">
              <span className="text-sm text-muted-foreground">{user?.email}</span>
              <Button
                variant="ghost"
                size="icon"
                onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}
              >
                {theme === 'dark' ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
              </Button>
              <Button variant="outline" onClick={() => logout({ logoutParams: { returnTo: window.location.origin } })}>
                <LogOut className="h-4 w-4 mr-2" />
                Logout
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        <div className="mb-6 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Input
              type="month"
              value={currentMonth}
              onChange={(e) => setCurrentMonth(e.target.value)}
              className="w-48"
            />
            <Button onClick={handleGenerateRecurring} variant="outline">
              Generate Recurring
            </Button>
          </div>
          <Button onClick={() => {
            setEditingExpense(undefined);
            setIsExpenseFormOpen(true);
          }}>
            <Plus className="h-4 w-4 mr-2" />
            Add Expense
          </Button>
        </div>

        <Tabs defaultValue="overview" className="space-y-4">
          <TabsList>
            <TabsTrigger value="overview">Overview</TabsTrigger>
            <TabsTrigger value="expenses">Expenses</TabsTrigger>
            <TabsTrigger value="budget">Budget</TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="space-y-4">
            {overview && <MonthlyOverview overview={overview} />}
          </TabsContent>

          <TabsContent value="expenses" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle>Filters</CardTitle>
              </CardHeader>
              <CardContent className="flex gap-4">
                <div className="flex-1">
                  <div className="relative">
                    <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
                    <Input
                      placeholder="Search expenses..."
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      className="pl-9"
                    />
                  </div>
                </div>
                <Select value={filterCategory} onValueChange={setFilterCategory}>
                  <SelectTrigger className="w-48">
                    <SelectValue placeholder="All categories" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All categories</SelectItem>
                    {categories.map((cat) => (
                      <SelectItem key={cat.id} value={cat.id.toString()}>
                        {cat.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </CardContent>
            </Card>

            <ExpenseList
              expenses={filteredExpenses}
              onEdit={handleEditExpense}
              onDelete={handleDeleteExpense}
            />
          </TabsContent>

          <TabsContent value="budget" className="space-y-4">
            <BudgetManager
              month={currentMonth}
              budget={budget}
              onSave={handleSaveBudget}
            />
          </TabsContent>
        </Tabs>
      </main>

      <ExpenseForm
        open={isExpenseFormOpen}
        onOpenChange={(open) => {
          setIsExpenseFormOpen(open);
          if (!open) setEditingExpense(undefined);
        }}
        categories={categories}
        onSubmit={handleAddExpense}
        expense={editingExpense}
      />
    </div>
  );
}
