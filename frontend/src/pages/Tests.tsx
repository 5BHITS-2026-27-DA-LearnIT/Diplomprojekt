import { useTitle } from '../hooks/useTitle'
 
export default function Tests() {
  useTitle('Tests')
  return <h1 className="text-title">Tests</h1>
}
