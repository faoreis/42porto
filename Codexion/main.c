/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.c                                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:28:18 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:28:21 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	ft_error(char *message)
{
	fprintf(stderr, "Error: %s\n", message);
	return (1);
}

int	main(int argc, char **argv)
{
	t_sim	sim;
	int		started;

	if (argc != 9)
		return (ft_error("wrong number of arguments"));
	if (!ft_validate_args(argv) || !ft_init_params(argv, &sim.params))
		return (ft_error("invalid arguments"));
	if (!ft_init_sim(&sim))
		return (ft_error("initialization failed"));
	started = ft_start_threads(&sim);
	ft_join_threads(&sim);
	ft_destroy_sim(&sim);
	if (!started)
		return (ft_error("thread creation failed"));
	return (0);
}
