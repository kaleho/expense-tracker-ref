import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Budget } from '@/types';

interface BudgetManagerProps {
  month: string;
  budget: Budget | null;
  onSave: (amount: number) => void;
}

export function BudgetManager({ month, budget, onSave }: BudgetManagerProps) {
  const [amount, setAmount] = useState<number>(0);
  const [isEditing, setIsEditing] = useState(false);

  useEffect(() => {
    if (budget) {
      setAmount(budget.amount);
      setIsEditing(false);
    } else {
      setAmount(0);
      setIsEditing(false);
    }
  }, [budget, month]);

  const handleSave = () => {
    onSave(amount);
    setIsEditing(false);
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Monthly Budget</CardTitle>
      </CardHeader>
      <CardContent>
        {!isEditing && budget ? (
          <div className="flex items-center justify-between">
            <div>
              <p className="text-2xl font-bold">${budget.amount.toFixed(2)}</p>
              <p className="text-sm text-muted-foreground">Budget for {month}</p>
            </div>
            <Button onClick={() => setIsEditing(true)}>Edit</Button>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="grid gap-2">
              <Label htmlFor="budget-amount">Budget Amount</Label>
              <Input
                id="budget-amount"
                type="number"
                step="0.01"
                value={amount || ''}
                onChange={(e) => setAmount(parseFloat(e.target.value) || 0)}
              />
            </div>
            <div className="flex gap-2">
              <Button onClick={handleSave}>{budget ? 'Update' : 'Set'} Budget</Button>
              {isEditing && (
                <Button variant="outline" onClick={() => setIsEditing(false)}>
                  Cancel
                </Button>
              )}
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
