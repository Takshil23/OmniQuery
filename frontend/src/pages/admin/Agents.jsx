import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { 
  Server, 
  AlertCircle, 
  CheckCircle, 
  Clock, 
  RefreshCw,
  Search,
  Filter,
  ChevronDown,
  ChevronUp
} from 'lucide-react';
import AdminLayout from '../../components/admin/AdminLayout';
import { getAgentLogs, getAgentStatus } from '../../services/admin';

const StatusBadge = ({ status }) => {
  if (status === 'active') {
    return (
      <span className="px-2 py-1 text-xs rounded-full bg-green-900/50 text-green-400 border border-green-600 flex items-center">
        <CheckCircle className="h-3 w-3 mr-1" />
        Active
      </span>
    );
  } else {
    return (
      <span className="px-2 py-1 text-xs rounded-full bg-gray-800 text-gray-400 border border-gray-700 flex items-center">
        <Clock className="h-3 w-3 mr-1" />
        Inactive
      </span>
    );
  }
};

const AgentCard = ({ name, status, lastActive, totalTasks, onRefresh }) => {
  const formatDate = (dateString) => {
    if (!dateString) return 'Never';
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };
  
  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-gray-800 rounded-lg shadow-lg overflow-hidden border border-gray-700"
    >
      <div className="p-6">
        <div className="flex justify-between items-start mb-4">
          <div className="flex items-center">
            <div className={`p-3 rounded-full ${status === 'active' ? 'bg-green-500/20 text-green-500' : 'bg-gray-700 text-gray-400'}`}>
              <Server className="h-6 w-6" />
            </div>
            <h3 className="ml-3 text-lg font-bold text-white">{name}</h3>
          </div>
          <StatusBadge status={status} />
        </div>
        
        <div className="space-y-2">
          <div className="flex justify-between">
            <span className="text-gray-400 text-sm">Last Active:</span>
            <span className="text-white text-sm">{formatDate(lastActive)}</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-400 text-sm">Total Tasks:</span>
            <span className="text-white text-sm">{totalTasks}</span>
          </div>
        </div>
      </div>
      <div className="border-t border-gray-700 px-4 py-3 bg-gray-900/50">
        <button 
          onClick={() => onRefresh(name)}
          className="text-sm text-gray-400 hover:text-emerald-400 transition-colors flex items-center"
        >
          <RefreshCw className="h-4 w-4 mr-1" />
          Refresh Status
        </button>
      </div>
    </motion.div>
  );
};

const LogTable = ({ logs, loading }) => {
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };
  
  return (
    <div className="bg-gray-800 rounded-lg shadow overflow-hidden">
      {loading ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-emerald-500"></div>
        </div>
      ) : logs.length === 0 ? (
        <div className="p-8 text-center">
          <Server className="h-12 w-12 text-gray-600 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-white mb-1">No logs found</h3>
          <p className="text-gray-400">There are no agent logs in the system yet</p>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-700">
            <thead className="bg-gray-700">
              <tr>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                  Agent
                </th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                  Task
                </th>
                <th scope="col" className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">
                  Timestamp
                </th>
              </tr>
            </thead>
            <tbody className="bg-gray-800 divide-y divide-gray-700">
              {logs.map((log) => (
                <motion.tr 
                  key={log.id}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  className="hover:bg-gray-750"
                >
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center">
                      <Server className="h-4 w-4 text-emerald-500 mr-2" />
                      <span className="text-white">{log.agent_name}</span>
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <span className="text-gray-300">{log.task_summary}</span>
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-400">
                    {formatDate(log.timestamp)}
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

const Agents = () => {
  const [agentStatus, setAgentStatus] = useState({});
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [logsLoading, setLogsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filterAgent, setFilterAgent] = useState('');
  const [timeRange, setTimeRange] = useState(7); // days
  const [sortDirection, setSortDirection] = useState('desc');
  
  useEffect(() => {
    fetchAgentStatus();
    fetchAgentLogs();
  }, []);
  
  useEffect(() => {
    fetchAgentLogs();
  }, [filterAgent, timeRange, sortDirection]);
  
  const fetchAgentStatus = async () => {
    try {
      setLoading(true);
      const data = await getAgentStatus();
      setAgentStatus(data.agents);
    } catch (err) {
      console.error('Error fetching agent status:', err);
      setError('Failed to load agent status. Please try again.');
    } finally {
      setLoading(false);
    }
  };
  
  const fetchAgentLogs = async () => {
    try {
      setLogsLoading(true);
      const params = {
        days: timeRange,
      };
      
      if (filterAgent) {
        params.agent_name = filterAgent;
      }
      
      const data = await getAgentLogs(params);
      
      // Sort logs by timestamp
      const sortedLogs = [...data].sort((a, b) => {
        const aDate = new Date(a.timestamp);
        const bDate = new Date(b.timestamp);
        return sortDirection === 'desc' ? bDate - aDate : aDate - bDate;
      });
      
      setLogs(sortedLogs);
    } catch (err) {
      console.error('Error fetching agent logs:', err);
      setError('Failed to load agent logs. Please try again.');
    } finally {
      setLogsLoading(false);
    }
  };
  
  const handleRefresh = async (agentName) => {
    try {
      await fetchAgentStatus();
      if (filterAgent === agentName || filterAgent === '') {
        await fetchAgentLogs();
      }
    } catch (err) {
      console.error('Error refreshing agent data:', err);
      setError('Failed to refresh agent data. Please try again.');
    }
  };
  
  const toggleSortDirection = () => {
    setSortDirection(sortDirection === 'desc' ? 'asc' : 'desc');
  };
  
  const filteredLogs = logs.filter(
    log => log.task_summary.toLowerCase().includes(searchTerm.toLowerCase())
  );
  
  return (
    <AdminLayout>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-white">Agent Monitoring</h1>
        <p className="text-gray-400 mt-1">Monitor and manage your AI agents</p>
      </div>
      
      {/* Error Message */}
      {error && (
        <div className="bg-red-900/50 border border-red-500 text-red-200 px-4 py-3 rounded mb-6 flex items-start">
          <AlertCircle className="h-5 w-5 mr-2 mt-0.5 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}
      
      {/* Agent Status Cards */}
      <h2 className="text-xl font-bold text-white mb-4">Agent Status</h2>
      {loading ? (
        <div className="flex justify-center items-center h-40">
          <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-emerald-500"></div>
        </div>
      ) : Object.keys(agentStatus).length === 0 ? (
        <div className="bg-gray-800 rounded-lg p-8 text-center">
          <Server className="h-12 w-12 text-gray-600 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-white mb-1">No agents found</h3>
          <p className="text-gray-400">There are no agents configured in the system</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 mb-10">
          {Object.entries(agentStatus).map(([name, data]) => (
            <AgentCard
              key={name}
              name={name}
              status={data.status}
              lastActive={data.last_active}
              totalTasks={data.total_tasks}
              onRefresh={handleRefresh}
            />
          ))}
        </div>
      )}
      
      {/* Agent Logs */}
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-4">
        <h2 className="text-xl font-bold text-white mb-4 md:mb-0">Agent Activity Logs</h2>
        <div className="flex flex-wrap gap-2">
          <div className="bg-gray-800 rounded-lg p-1 flex items-center">
            <div className="px-3">
              <Search className="h-4 w-4 text-gray-400" />
            </div>
            <input
              type="text"
              placeholder="Search logs..."
              className="bg-transparent border-none focus:outline-none text-white px-2 py-1 text-sm w-32 md:w-auto"
              value={searchTerm}
              onChange={e => setSearchTerm(e.target.value)}
            />
          </div>
          
          <div className="bg-gray-800 rounded-lg p-1 flex items-center">
            <div className="px-3">
              <Filter className="h-4 w-4 text-gray-400" />
            </div>
            <select
              className="bg-transparent border-none focus:outline-none text-white px-2 py-1 text-sm"
              value={filterAgent}
              onChange={e => setFilterAgent(e.target.value)}
            >
              <option value="">All Agents</option>
              {Object.keys(agentStatus).map(name => (
                <option key={name} value={name}>{name}</option>
              ))}
            </select>
          </div>
          
          <div className="bg-gray-800 rounded-lg p-1 flex items-center">
            <div className="px-3">
              <Clock className="h-4 w-4 text-gray-400" />
            </div>
            <select
              className="bg-transparent border-none focus:outline-none text-white px-2 py-1 text-sm"
              value={timeRange}
              onChange={e => setTimeRange(parseInt(e.target.value))}
            >
              <option value="1">Last 24 hours</option>
              <option value="7">Last 7 days</option>
              <option value="30">Last 30 days</option>
              <option value="90">Last 90 days</option>
            </select>
          </div>
          
          <button
            onClick={toggleSortDirection}
            className="bg-gray-800 rounded-lg p-2 text-gray-400 hover:text-white flex items-center"
          >
            {sortDirection === 'desc' ? (
              <ChevronDown className="h-4 w-4" />
            ) : (
              <ChevronUp className="h-4 w-4" />
            )}
          </button>
        </div>
      </div>
      
      <LogTable logs={filteredLogs} loading={logsLoading} />
    </AdminLayout>
  );
};

export default Agents; 