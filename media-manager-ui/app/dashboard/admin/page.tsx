export default function AdminPage() {
  return (
    <div>
      <h1 className="text-2xl font-bold mb-4 text-black">Admin Settings</h1>
      <div className="bg-white p-6 rounded shadow">
        <h3 className="text-lg font-semibold mb-4 text-black">Company Settings</h3>
        <form className="space-y-4">
            <div>
                <label className="block text-sm font-medium text-gray-700">Company Name</label>
                <input type="text" className="mt-1 block w-full border border-gray-300 rounded-md shadow-sm p-2 text-black" defaultValue="My Company" />
            </div>
            <div>
                <label className="block text-sm font-medium text-gray-700">Team Members</label>
                <div className="mt-2">
                    <p className="text-sm text-gray-500">Manage your team access here.</p>
                </div>
            </div>
            <button className="bg-gray-800 text-white px-4 py-2 rounded hover:bg-gray-700">Save Changes</button>
        </form>
      </div>
    </div>
  );
}
