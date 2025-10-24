'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Textarea } from '@/components/ui/textarea'
import { Checkbox } from '@/components/ui/checkbox'
import { Download, FileText, Archive, Loader2 } from 'lucide-react'

export function ActionsPanel() {
  const [jsaForm, setJsaForm] = useState({
    task: '',
    height_m: '',
    wind_kmh: '',
    crew_size: '',
    equipment: [] as string[],
    trade: '',
    jurisdiction: ''
  })

  const [auditForm, setAuditForm] = useState({
    site: '',
    start_date: '',
    end_date: '',
    trade: '',
    jurisdiction: ''
  })

  const [isGeneratingJsa, setIsGeneratingJsa] = useState(false)
  const [isGeneratingAudit, setIsGeneratingAudit] = useState(false)
  const [jsaUrl, setJsaUrl] = useState('')
  const [auditUrl, setAuditUrl] = useState('')

  const equipmentOptions = [
    'Scaffolding',
    'Ladder',
    'Aerial Lift',
    'Crane',
    'Excavator',
    'Welding Equipment',
    'Power Tools',
    'Safety Harness',
    'Hard Hat',
    'Safety Glasses'
  ]

  const handleJsaSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsGeneratingJsa(true)

    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_BACKEND_URL}/action/jsa`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          ...jsaForm,
          height_m: parseFloat(jsaForm.height_m),
          wind_kmh: parseFloat(jsaForm.wind_kmh),
          crew_size: parseInt(jsaForm.crew_size)
        }),
      })

      if (!response.ok) {
        throw new Error('Failed to generate JSA')
      }

      const data = await response.json()
      setJsaUrl(data.pdf_url)
    } catch (error) {
      console.error('Error:', error)
    } finally {
      setIsGeneratingJsa(false)
    }
  }

  const handleAuditSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsGeneratingAudit(true)

    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_BACKEND_URL}/action/audit-pack`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(auditForm),
      })

      if (!response.ok) {
        throw new Error('Failed to generate audit pack')
      }

      const data = await response.json()
      setAuditUrl(data.zip_url)
    } catch (error) {
      console.error('Error:', error)
    } finally {
      setIsGeneratingAudit(false)
    }
  }

  const handleEquipmentChange = (equipment: string, checked: boolean) => {
    setJsaForm(prev => ({
      ...prev,
      equipment: checked 
        ? [...prev.equipment, equipment]
        : prev.equipment.filter(e => e !== equipment)
    }))
  }

  return (
    <div className="space-y-6">
      {/* JSA Generation */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <FileText className="h-5 w-5" />
            Generate JSA
          </CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleJsaSubmit} className="space-y-4">
            <div>
              <Label htmlFor="task">Task Description</Label>
              <Textarea
                id="task"
                value={jsaForm.task}
                onChange={(e) => setJsaForm(prev => ({ ...prev, task: e.target.value }))}
                placeholder="Describe the work task..."
                required
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="height">Height (m)</Label>
                <Input
                  id="height"
                  type="number"
                  step="0.1"
                  value={jsaForm.height_m}
                  onChange={(e) => setJsaForm(prev => ({ ...prev, height_m: e.target.value }))}
                  required
                />
              </div>
              <div>
                <Label htmlFor="wind">Wind Speed (km/h)</Label>
                <Input
                  id="wind"
                  type="number"
                  value={jsaForm.wind_kmh}
                  onChange={(e) => setJsaForm(prev => ({ ...prev, wind_kmh: e.target.value }))}
                  required
                />
              </div>
            </div>

            <div>
              <Label htmlFor="crew">Crew Size</Label>
              <Input
                id="crew"
                type="number"
                min="1"
                value={jsaForm.crew_size}
                onChange={(e) => setJsaForm(prev => ({ ...prev, crew_size: e.target.value }))}
                required
              />
            </div>

            <div>
              <Label>Equipment</Label>
              <div className="grid grid-cols-2 gap-2 mt-2">
                {equipmentOptions.map((equipment) => (
                  <div key={equipment} className="flex items-center space-x-2">
                    <Checkbox
                      id={equipment}
                      checked={jsaForm.equipment.includes(equipment)}
                      onCheckedChange={(checked) => handleEquipmentChange(equipment, checked as boolean)}
                    />
                    <Label htmlFor={equipment} className="text-sm">
                      {equipment}
                    </Label>
                  </div>
                ))}
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="trade">Trade</Label>
                <Select value={jsaForm.trade} onValueChange={(value) => setJsaForm(prev => ({ ...prev, trade: value }))}>
                  <SelectTrigger>
                    <SelectValue placeholder="Select trade" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="electrical">Electrical</SelectItem>
                    <SelectItem value="plumbing">Plumbing</SelectItem>
                    <SelectItem value="general">General</SelectItem>
                    <SelectItem value="structural">Structural</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div>
                <Label htmlFor="jurisdiction">Jurisdiction</Label>
                <Select value={jsaForm.jurisdiction} onValueChange={(value) => setJsaForm(prev => ({ ...prev, jurisdiction: value }))}>
                  <SelectTrigger>
                    <SelectValue placeholder="Select jurisdiction" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="SK">Saskatchewan</SelectItem>
                    <SelectItem value="ON">Ontario</SelectItem>
                    <SelectItem value="NS">Nova Scotia</SelectItem>
                    <SelectItem value="Federal">Federal</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            <Button type="submit" className="w-full" disabled={isGeneratingJsa}>
              {isGeneratingJsa ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Generating...
                </>
              ) : (
                'Generate JSA'
              )}
            </Button>

            {jsaUrl && (
              <Button
                variant="outline"
                className="w-full"
                onClick={() => window.open(jsaUrl, '_blank')}
              >
                <Download className="mr-2 h-4 w-4" />
                Download PDF
              </Button>
            )}
          </form>
        </CardContent>
      </Card>

      {/* Audit Pack Generation */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Archive className="h-5 w-5" />
            Create Audit Pack
          </CardTitle>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleAuditSubmit} className="space-y-4">
            <div>
              <Label htmlFor="site">Site Name</Label>
              <Input
                id="site"
                value={auditForm.site}
                onChange={(e) => setAuditForm(prev => ({ ...prev, site: e.target.value }))}
                placeholder="Enter site name..."
                required
              />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="start_date">Start Date</Label>
                <Input
                  id="start_date"
                  type="date"
                  value={auditForm.start_date}
                  onChange={(e) => setAuditForm(prev => ({ ...prev, start_date: e.target.value }))}
                  required
                />
              </div>
              <div>
                <Label htmlFor="end_date">End Date</Label>
                <Input
                  id="end_date"
                  type="date"
                  value={auditForm.end_date}
                  onChange={(e) => setAuditForm(prev => ({ ...prev, end_date: e.target.value }))}
                  required
                />
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <Label htmlFor="audit_trade">Trade (Optional)</Label>
                <Select value={auditForm.trade} onValueChange={(value) => setAuditForm(prev => ({ ...prev, trade: value }))}>
                  <SelectTrigger>
                    <SelectValue placeholder="All trades" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="electrical">Electrical</SelectItem>
                    <SelectItem value="plumbing">Plumbing</SelectItem>
                    <SelectItem value="general">General</SelectItem>
                    <SelectItem value="structural">Structural</SelectItem>
                  </SelectContent>
                </Select>
              </div>
              <div>
                <Label htmlFor="audit_jurisdiction">Jurisdiction (Optional)</Label>
                <Select value={auditForm.jurisdiction} onValueChange={(value) => setAuditForm(prev => ({ ...prev, jurisdiction: value }))}>
                  <SelectTrigger>
                    <SelectValue placeholder="All jurisdictions" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="SK">Saskatchewan</SelectItem>
                    <SelectItem value="ON">Ontario</SelectItem>
                    <SelectItem value="NS">Nova Scotia</SelectItem>
                    <SelectItem value="Federal">Federal</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            </div>

            <Button type="submit" className="w-full" disabled={isGeneratingAudit}>
              {isGeneratingAudit ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Creating...
                </>
              ) : (
                'Create Audit Pack'
              )}
            </Button>

            {auditUrl && (
              <Button
                variant="outline"
                className="w-full"
                onClick={() => window.open(auditUrl, '_blank')}
              >
                <Download className="mr-2 h-4 w-4" />
                Download ZIP
              </Button>
            )}
          </form>
        </CardContent>
      </Card>
    </div>
  )
}









