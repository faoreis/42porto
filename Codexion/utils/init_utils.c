/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   init_utils.c                                       :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: faribeir <faribeir@student.42porto.com>    +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/30 13:30:17 by faribeir          #+#    #+#             */
/*   Updated: 2026/12/30 13:30:19 by faribeir         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#include "codexion.h"

static int	init_dongle(t_dongle *dongle)
{
	dongle->in_use = 0;
	dongle->available_at = 0;
	if (!heap_init(&dongle->queue, 2))
		return (0);
	if (pthread_mutex_init(&dongle->mutex, NULL) != 0)
	{
		heap_free(&dongle->queue);
		return (0);
	}
	if (pthread_cond_init(&dongle->cond, NULL) != 0)
	{
		pthread_mutex_destroy(&dongle->mutex);
		heap_free(&dongle->queue);
		return (0);
	}
	return (1);
}

int	ft_init_dongles(t_sim *sim)
{
	long	n;

	n = sim->params.number_of_coders;
	sim->dongles = malloc(sizeof(t_dongle) * n);
	if (sim->dongles == NULL)
		return (0);
	while (sim->dongles_ready < n)
	{
		if (!init_dongle(&sim->dongles[sim->dongles_ready]))
			return (0);
		sim->dongles_ready++;
	}
	return (1);
}

static void	set_dongles(t_sim *sim, t_coder *coder, long i)
{
	long	n;

	n = sim->params.number_of_coders;
	coder->first = &sim->dongles[i];
	coder->second = NULL;
	if (n == 1)
		return ;
	coder->second = &sim->dongles[(i + 1) % n];
	if (i == n - 1)
	{
		coder->first = &sim->dongles[0];
		coder->second = &sim->dongles[i];
	}
}

static int	init_coder(t_sim *sim, long i)
{
	t_coder	*coder;

	coder = &sim->coders[i];
	coder->id = i + 1;
	coder->last_compile_start = 0;
	coder->compiles_done = 0;
	coder->sim = sim;
	set_dongles(sim, coder, i);
	if (pthread_mutex_init(&coder->state_mutex, NULL) != 0)
		return (0);
	return (1);
}

int	ft_init_coders(t_sim *sim)
{
	long	n;

	n = sim->params.number_of_coders;
	sim->coders = malloc(sizeof(t_coder) * n);
	if (sim->coders == NULL)
		return (0);
	while (sim->coders_ready < n)
	{
		if (!init_coder(sim, sim->coders_ready))
			return (0);
		sim->coders_ready++;
	}
	return (1);
}
