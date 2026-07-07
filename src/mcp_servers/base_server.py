"""Base MCP Server abstraction for all agents"""

import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from fastmcp import FastMCP


logger = logging.getLogger(__name__)


class BaseMCPServer(ABC):
    """Base class for all MCP servers implementing standardized patterns"""

    def __init__(self, name: str, description: str):
        """Initialize MCP server

        Args:
            name: Server name (e.g., 'ApplicantDB', 'RiskRulesDB')
            description: Server description for documentation
        """
        self.name = name
        self.description = description
        self.server = FastMCP(name, instructions=description)
        self._tools = {}

    def register_tool(
        self,
        name: str,
        description: str,
        handler: callable,
        input_schema: Dict[str, Any]
    ):
        """Register a tool with the MCP server

        Args:
            name: Tool name
            description: Tool description
            handler: Async callable that implements the tool
            input_schema: JSON schema for tool inputs
        """
        self.server.tool(handler, name=name, description=description)

        self._tools[name] = {
            "description": description,
            "input_schema": input_schema,
            "handler": handler
        }

    async def connect_to_database(self) -> bool:
        """Override in subclass to establish database connection

        Returns:
            bool: True if connection successful, False otherwise
        """
        return True

    async def disconnect_from_database(self) -> bool:
        """Override in subclass to close database connection

        Returns:
            bool: True if disconnection successful, False otherwise
        """
        return True

    @abstractmethod
    async def initialize_tools(self):
        """Initialize all tools for this server

        Must be implemented by subclasses to register their specific tools
        """
        pass

    async def startup(self):
        """Perform startup operations"""
        logger.info(f"Starting {self.name} MCP Server")
        await self.connect_to_database()
        await self.initialize_tools()
        logger.info(f"{self.name} initialized with {len(self._tools)} tools")

    async def shutdown(self):
        """Perform shutdown operations"""
        logger.info(f"Shutting down {self.name} MCP Server")
        await self.disconnect_from_database()

    def get_tools_info(self) -> Dict[str, Any]:
        """Get information about all registered tools

        Returns:
            Dictionary with tool names and descriptions
        """
        return self._tools

    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming MCP request

        Args:
            request: MCP request object

        Returns:
            MCP response object
        """
        try:
            result = await self.server.call_tool(request.get("name"), request.get("arguments", {}))
            return result
        except Exception as e:
            logger.error(f"Error processing request: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "agent": self.name
            }

    def get_metadata(self) -> Dict[str, Any]:
        """Get server metadata

        Returns:
            Dictionary with server information
        """
        return {
            "name": self.name,
            "description": self.description,
            "tools": self.get_tools_info()
        }
