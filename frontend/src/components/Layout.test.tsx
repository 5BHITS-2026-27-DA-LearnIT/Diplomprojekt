import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter, Routes, Route } from 'react-router-dom'
import Layout from './Layout'
 
describe('Layout', () => {
  it('markiert die aktive Seite', () => {
    render(
      <MemoryRouter initialEntries={['/lernen']}>
        <Routes>
          <Route element={<Layout />}>
            <Route path="lernen" element={<h1>Lernen</h1>} />
          </Route>
        </Routes>
      </MemoryRouter>,
    )
    // im Test gibt es beide Navigationen (kein CSS geladen), daher getAll...
    const links = screen.getAllByRole('link', { name: 'Lernen' })
    expect(links[0]).toHaveAttribute('aria-current', 'page')
  })
})
