import { Expense, Category } from '@/types';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Pencil, Trash2, RefreshCw } from 'lucide-react';
import { format } from 'date-fns';

interface ExpenseListProps {
  expenses: Expense[];
  onEdit: (expense: Expense) => void;
  onDelete: (id: number) => void;
}

export function ExpenseList({ expenses, onEdit, onDelete }: ExpenseListProps) {
  if (expenses.length === 0) {
    return (
      <Card>
        <CardContent className="p-8 text-center text-muted-foreground">
          No expenses found. Add your first expense to get started!
        </CardContent>
      </Card>
    );
  }

  return (
    <div className="space-y-2">
      {expenses.map((expense) => (
        <Card key={expense.id}>
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  <h3 className="font-semibold">{expense.description}</h3>
                  {expense.is_recurring && (
                    <RefreshCw className="h-4 w-4 text-muted-foreground" title="Recurring expense" />
                  )}
                </div>
                <div className="text-sm text-muted-foreground">
                  {expense.category_name} • {format(new Date(expense.date), 'MMM d, yyyy')}
                </div>
              </div>
              <div className="flex items-center gap-4">
                <div className="text-lg font-bold">${expense.amount.toFixed(2)}</div>
                <div className="flex gap-2">
                  <Button variant="ghost" size="icon" onClick={() => onEdit(expense)}>
                    <Pencil className="h-4 w-4" />
                  </Button>
                  <Button variant="ghost" size="icon" onClick={() => onDelete(expense.id)}>
                    <Trash2 className="h-4 w-4 text-destructive" />
                  </Button>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
